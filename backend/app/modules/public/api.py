"""
Публичные HTTP-эндпоинты StudyHub (только безопасные DTO).
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import lead_rate_limit, public_rate_limit, require_auth
from app.core import UserRole, get_db_session
from app.modules.identity import User

from .schemas import (
    PublicBranchResponse,
    PublicCourseCard,
    PublicCourseDetailResponse,
    PublicLeadCreatedResponse,
    PublicLeadCreateRequest,
    PublicReviewCreatedResponse,
    PublicReviewCreateRequest,
    PublicReviewResponse,
    PublicTeacherResponse,
    PublicUpcomingGroupResponse,
)
from .services import (
    create_public_lead,
    create_public_review,
    get_public_branches,
    get_public_course_detail,
    get_public_courses,
    get_public_reviews,
    get_public_teacher,
    get_public_teachers,
    get_public_upcoming_groups,
)
from .utils import resolve_request_locale

router: APIRouter = APIRouter(prefix="/public", tags=["public"])


@router.get(
    "/courses",
    response_model=list[PublicCourseCard],
    dependencies=[Depends(public_rate_limit)],
    summary="Публичный каталог курсов",
)
async def get_public_course_list(
    accept_language: str | None = Header(default=None, alias="Accept-Language"),
    session: AsyncSession = Depends(get_db_session),
) -> list[PublicCourseCard]:
    """
    Возвращает опубликованные публичные курсы.

    Args:
        accept_language: Заголовок `Accept-Language` для локализации.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicCourseCard]: Карточки курсов по whitelist-DTO.

    Notes:
        Ответ кэшируется в Redis и инвалидируется версией `catalog:public:version`.

    Examples:
        >>> response = client.get("/api/v1/public/courses")
    """
    locale: str = resolve_request_locale(accept_language)

    return await get_public_courses(session, locale)


@router.get(
    "/courses/{slug}",
    response_model=PublicCourseDetailResponse,
    dependencies=[Depends(public_rate_limit)],
    summary="Карточка публичного курса",
)
async def get_public_course(
    slug: str,
    accept_language: str | None = Header(default=None, alias="Accept-Language"),
    session: AsyncSession = Depends(get_db_session),
) -> PublicCourseDetailResponse:
    """
    Возвращает детальную публичную карточку курса.

    Args:
        slug: Slug курса.
        accept_language: Заголовок `Accept-Language` для локализации.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PublicCourseDetailResponse: Курс с планом, ценами и преподавателями.

    Raises:
        NotFoundError: Если публичный курс не найден.

    Notes:
        Контакты, ставки и нагрузка в ответ не входят.

    Examples:
        >>> response = client.get("/api/v1/public/courses/english-b1")
    """
    locale: str = resolve_request_locale(accept_language)

    return await get_public_course_detail(session, slug, locale)


@router.get(
    "/upcoming-groups",
    response_model=list[PublicUpcomingGroupResponse],
    dependencies=[Depends(public_rate_limit)],
    summary="Ближайшие наборы",
)
async def get_upcoming_groups(
    session: AsyncSession = Depends(get_db_session),
) -> list[PublicUpcomingGroupResponse]:
    """
    Возвращает ближайшие публичные наборы групп.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicUpcomingGroupResponse]: Наборы с расписанием и свободными местами.

    Notes:
        Группы в закрытых/непубличных филиалах и скрытых курсах не показываются.

    Examples:
        >>> response = client.get("/api/v1/public/upcoming-groups")
    """
    return await get_public_upcoming_groups(session)


@router.get(
    "/branches",
    response_model=list[PublicBranchResponse],
    dependencies=[Depends(public_rate_limit)],
    summary="Публичные филиалы",
)
async def get_public_branch_list(
    session: AsyncSession = Depends(get_db_session),
) -> list[PublicBranchResponse]:
    """
    Возвращает публичные открытые филиалы.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicBranchResponse]: Публичные филиалы без контактов.

    Notes:
        Закрытые и непубличные филиалы не возвращаются.

    Examples:
        >>> response = client.get("/api/v1/public/branches")
    """
    return await get_public_branches(session)


@router.get(
    "/teachers",
    response_model=list[PublicTeacherResponse],
    dependencies=[Depends(public_rate_limit)],
    summary="Публичные преподаватели",
)
async def get_public_teacher_list(
    session: AsyncSession = Depends(get_db_session),
) -> list[PublicTeacherResponse]:
    """
    Возвращает публичные профили преподавателей.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicTeacherResponse]: Опубликованные профили с публичной активностью.

    Notes:
        Контакты, ставки и нагрузка не раскрываются.

    Examples:
        >>> response = client.get("/api/v1/public/teachers")
    """
    return await get_public_teachers(session)


@router.get(
    "/teachers/{teacher_id}",
    response_model=PublicTeacherResponse,
    dependencies=[Depends(public_rate_limit)],
    summary="Публичный профиль преподавателя",
)
async def get_public_teacher_item(
    teacher_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> PublicTeacherResponse:
    """
    Возвращает публичный профиль преподавателя по UUID.

    Args:
        teacher_id: UUID преподавателя.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PublicTeacherResponse: Публичный профиль.

    Raises:
        NotFoundError: Если профиль не опубликован или не имеет публичной активности.

    Notes:
        Неопубликованные профили скрываются за `404`.

    Examples:
        >>> response = client.get(f"/api/v1/public/teachers/{teacher_id}")
    """
    return await get_public_teacher(session, teacher_id)


@router.get(
    "/reviews",
    response_model=list[PublicReviewResponse],
    dependencies=[Depends(public_rate_limit)],
    summary="Публичные отзывы о курсах",
)
async def get_public_review_list(
    course_id: UUID | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> list[PublicReviewResponse]:
    """
    Возвращает одобренные публичные отзывы о курсах.

    Args:
        course_id: Необязательный фильтр по курсу.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicReviewResponse]: Публичные отзывы от новых к старым.

    Notes:
        Неодобренные и скрытые отзывы не показываются; имена обезличенных
        авторов заменяются на «Студент».

    Examples:
        >>> response = client.get("/api/v1/public/reviews")
    """
    return await get_public_reviews(session, course_id)


@router.post(
    "/reviews",
    response_model=PublicReviewCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(public_rate_limit)],
    summary="Отзыв о курсе (с модерацией)",
)
async def post_public_review(
    payload: PublicReviewCreateRequest,
    current_user: User = Depends(require_auth("feedback:write", roles=frozenset({UserRole.STUDENT}))),
    session: AsyncSession = Depends(get_db_session),
) -> PublicReviewCreatedResponse:
    """
    Создаёт отзыв о курсе из публичного интерфейса.

    Args:
        payload: Курс, оценка и текст отзыва.
        current_user: Авторизованный студент с записью на курс.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PublicReviewCreatedResponse: UUID и статус `pending` созданного отзыва.

    Raises:
        NotFoundError: Если курс не найден.
        ForbiddenError: Если нет записи на курс (`course_record_required`).
        UnprocessableError: Если текст отзыва пуст.

    Notes:
        Отзыв публикуется только после одобрения модератором.

    Examples:
        >>> response = client.post(
        ...     "/api/v1/public/reviews",
        ...     json={"course_id": course_id, "rating": 5, "text": "Отличный курс"},
        ...     headers=student_headers,
        ... )
    """
    return await create_public_review(session, current_user, payload)


@router.post(
    "/leads",
    response_model=PublicLeadCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(lead_rate_limit)],
    summary="Публичная заявка на курс",
)
async def post_public_lead(
    payload: PublicLeadCreateRequest,
    session: AsyncSession = Depends(get_db_session),
) -> PublicLeadCreatedResponse:
    """
    Создаёт лид из публичной формы заявки.

    Args:
        payload: Имя, контакт, курс/филиал и комментарий.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PublicLeadCreatedResponse: UUID и статус созданного лида.

    Raises:
        ConflictError: Если выбранный филиал закрыт.
        UnprocessableError: Если филиал или курс недоступны публично.

    Notes:
        Телефон шифруется; аккаунт студента не создаётся. Лимит — `rl:lead:{ip_hash}`.

    Examples:
        >>> response = client.post("/api/v1/public/leads", json={...})
    """
    return await create_public_lead(session, payload)


__all__ = ["router"]
