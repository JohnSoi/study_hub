"""
HTTP-эндпоинты модуля feedback: отзывы, оценки преподавателей и модерация.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import (
    MODERATION_ROLES,
    REVIEW_CREATE_ROLES,
    REVIEW_LIST_ROLES,
    TEACHER_RATING_STUDENT_ROLES,
    TEACHER_RATING_SUMMARY_ROLES,
)
from .moderation_services import get_moderation_queue
from .rating_services import (
    get_own_teacher_rating,
    get_teacher_rating_summary,
    moderate_teacher_rating,
    upsert_teacher_rating,
)
from .review_services import (
    create_course_review,
    list_course_reviews,
    moderate_review,
)
from .schemas import (
    ModerationDecisionRequest,
    ModerationQueueResponse,
    ReviewCreateRequest,
    ReviewResponse,
    TeacherRatingResponse,
    TeacherRatingSummaryResponse,
    TeacherRatingUpsertRequest,
)

router: APIRouter = APIRouter(tags=["feedback"])


@router.get(
    "/courses/{course_id}/reviews",
    response_model=list[ReviewResponse],
    summary="Отзывы курса",
)
async def get_course_reviews(
    course_id: UUID,
    current_user: User = Depends(require_auth("feedback:read", roles=REVIEW_LIST_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[ReviewResponse]:
    """
    Возвращает отзывы курса с учётом роли пользователя.

    Args:
        course_id: UUID курса.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[ReviewResponse]: Отзывы курса от новых к старым.

    Raises:
        NotFoundError: Если курс не найден или вне видимой области модератора.
        ForbiddenError: Если роль не имеет доступа к списку отзывов.

    Notes:
        Студент видит только свои отзывы; администратор — все; директор и
        менеджер — отзывы курсов видимых филиалов.

    Examples:
        >>> response = client.get(f"/api/v1/courses/{course_id}/reviews", headers=headers)
    """
    return await list_course_reviews(session, current_user, course_id)


@router.post(
    "/courses/{course_id}/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Отзыв студента о курсе",
)
async def post_course_review(
    course_id: UUID,
    payload: ReviewCreateRequest,
    current_user: User = Depends(require_auth("feedback:write", roles=REVIEW_CREATE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> ReviewResponse:
    """
    Создаёт отзыв студента о курсе в статусе `pending`.

    Args:
        course_id: UUID курса.
        payload: Оценка 1–5 и текст отзыва.
        current_user: Студент с записью в группе курса.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        ReviewResponse: Созданный отзыв в статусе `pending`.

    Raises:
        NotFoundError: Если курс не найден.
        ForbiddenError: Если нет записи на курс (`course_record_required`).
        UnprocessableError: Если текст отзыва пуст.

    Notes:
        Отзыв публикуется только после одобрения модератором; `is_public`
        сбрасывается в `false` до решения.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/courses/{course_id}/reviews",
        ...     json={"rating": 5, "text": "Отличный курс"},
        ...     headers=student_headers,
        ... )
    """
    return await create_course_review(session, current_user, course_id, payload)


@router.post(
    "/reviews/{review_id}/moderate",
    response_model=ReviewResponse,
    summary="Модерация отзыва о курсе",
)
async def post_moderate_review(
    review_id: UUID,
    payload: ModerationDecisionRequest,
    current_user: User = Depends(require_auth("feedback:moderate", roles=MODERATION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> ReviewResponse:
    """
    Применяет решение модератора к отзыву о курсе.

    Args:
        review_id: UUID отзыва.
        payload: Решение и необязательная причина.
        current_user: Администратор, директор или менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        ReviewResponse: Обновлённый отзыв.

    Raises:
        NotFoundError: Если отзыв не найден или вне видимой области модератора.
        ForbiddenError: Если роль не может модерировать отзывы.
        UnprocessableError: Если при отклонении не указана причина
            (`moderation_reason_required`).

    Notes:
        При одобрении выставляется `is_public = true`; при отклонении отзыв
        скрывается. Аудит пишется без текста и имени автора.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/reviews/{review_id}/moderate",
        ...     json={"decision": "approve"},
        ...     headers=manager_headers,
        ... )
    """
    return await moderate_review(session, current_user, review_id, payload)


@router.get(
    "/teachers/{teacher_id}/rating",
    response_model=TeacherRatingResponse,
    summary="Своя оценка преподавателя",
)
async def get_teacher_rating(
    teacher_id: UUID,
    current_user: User = Depends(require_auth("feedback:read", roles=TEACHER_RATING_STUDENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherRatingResponse:
    """
    Возвращает собственную оценку студента для преподавателя.

    Args:
        teacher_id: UUID преподавателя.
        current_user: Студент.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherRatingResponse: Оценка студента.

    Raises:
        NotFoundError: Если преподаватель или оценка не найдены.
        ForbiddenError: Если роль не студент.

    Notes:
        Студенты не видят чужие оценки.

    Examples:
        >>> response = client.get(f"/api/v1/teachers/{teacher_id}/rating", headers=student_headers)
    """
    return await get_own_teacher_rating(session, current_user, teacher_id)


@router.put(
    "/teachers/{teacher_id}/rating",
    response_model=TeacherRatingResponse,
    summary="Оценка преподавателя студентом",
)
async def put_teacher_rating(
    teacher_id: UUID,
    payload: TeacherRatingUpsertRequest,
    current_user: User = Depends(require_auth("feedback:write", roles=TEACHER_RATING_STUDENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherRatingResponse:
    """
    Создаёт или редактирует оценку преподавателя студентом.

    Args:
        teacher_id: UUID преподавателя.
        payload: Оценка 1–5 и необязательный комментарий.
        current_user: Студент, учившийся или учащихся в группе преподавателя.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherRatingResponse: Созданная или обновлённая оценка.

    Raises:
        UnprocessableError: Если студент оценивает себя (`self_rating_forbidden`).
        ForbiddenError: Если нет записи в группе преподавателя (`rating_not_allowed`).
        NotFoundError: Если преподаватель не найден.

    Notes:
        Числовая оценка учитывается сразу; новый/изменённый комментарий уходит
        на модерацию, после чего публикуется без имён авторов.

    Examples:
        >>> response = client.put(
        ...     f"/api/v1/teachers/{teacher_id}/rating",
        ...     json={"rating": 5, "comment": "Отличный преподаватель"},
        ...     headers=student_headers,
        ... )
    """
    return await upsert_teacher_rating(session, current_user, teacher_id, payload)


@router.get(
    "/teachers/{teacher_id}/rating-summary",
    response_model=TeacherRatingSummaryResponse,
    summary="Сводка оценок преподавателя",
)
async def get_teacher_rating_summary_endpoint(
    teacher_id: UUID,
    current_user: User = Depends(require_auth("feedback:read", roles=TEACHER_RATING_SUMMARY_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherRatingSummaryResponse:
    """
    Возвращает сводку оценок преподавателя по роли пользователя.

    Args:
        teacher_id: UUID преподавателя.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherRatingSummaryResponse: Агрегаты, публичная средняя, одобренные
        комментарии и (для привилегированных ролей) оценки с авторами.

    Raises:
        NotFoundError: Если преподаватель не найден или вне области видимости.
        ForbiddenError: Если роль не может просматривать сводку.

    Notes:
        Преподаватель видит агрегаты и одобренные комментарии без имён; завуч,
        директор и админ видят авторов в своей области; публичная средняя
        скрыта до `TEACHER_RATING_MIN_COUNT` оценок.

    Examples:
        >>> response = client.get(f"/api/v1/teachers/{teacher_id}/rating-summary", headers=teacher_headers)
    """
    return await get_teacher_rating_summary(session, current_user, teacher_id)


@router.post(
    "/teacher-ratings/{rating_id}/moderate",
    response_model=TeacherRatingResponse,
    summary="Модерация комментария к оценке преподавателя",
)
async def post_moderate_teacher_rating(
    rating_id: UUID,
    payload: ModerationDecisionRequest,
    current_user: User = Depends(require_auth("feedback:moderate", roles=MODERATION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherRatingResponse:
    """
    Применяет решение модератора к комментарию оценки преподавателя.

    Args:
        rating_id: UUID оценки.
        payload: Решение и необязательная причина.
        current_user: Администратор, директор или менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherRatingResponse: Обновлённая оценка.

    Raises:
        NotFoundError: Если оценка не найдена или вне видимой области модератора.
        ForbiddenError: Если роль не может модерировать комментарии.
        ConflictError: Если комментарий не на модерации (`rating_comment_not_pending`).
        UnprocessableError: Если при отклонении не указана причина
            (`moderation_reason_required`).

    Notes:
        Числовая оценка не меняется; отклонённый комментарий скрывается; аудит
        пишется без текста и имени студента.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/teacher-ratings/{rating_id}/moderate",
        ...     json={"decision": "reject", "reason": "Нецензурная лексика"},
        ...     headers=manager_headers,
        ... )
    """
    return await moderate_teacher_rating(session, current_user, rating_id, payload)


@router.get(
    "/moderation/queue",
    response_model=ModerationQueueResponse,
    summary="Очередь модерации",
)
async def get_moderation_queue_endpoint(
    current_user: User = Depends(require_auth("feedback:moderate", roles=MODERATION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> ModerationQueueResponse:
    """
    Возвращает очередь модерации в области видимости пользователя.

    Args:
        current_user: Администратор, директор или менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        ModerationQueueResponse: Ожидающие отзывы и комментарии к оценкам.

    Raises:
        ForbiddenError: Если роль не может модерировать.

    Notes:
        Состав очереди ограничен видимыми филиалами модератора; преподаватели
        и студенты получают `403`.

    Examples:
        >>> response = client.get("/api/v1/moderation/queue", headers=manager_headers)
    """
    return await get_moderation_queue(session, current_user)


__all__ = ["router"]
