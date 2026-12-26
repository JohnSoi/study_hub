"""
Сервисы оценок преподавателей и модерации комментариев модуля feedback.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    log_audit,
    settings,
)
from app.modules.identity import User
from app.modules.notifications import add_outbox_event

from .access import (
    ensure_moderator_rating_access,
    ensure_teacher_summary_access,
    get_teacher_rating_or_404,
    get_teacher_target_or_404,
    student_can_rate_teacher,
)
from .consts import (
    TEACHER_RATING_MODERATED_EVENT_TYPE,
)
from .models import TeacherRating
from .schemas import (
    ModerationDecisionRequest,
    TeacherRatingResponse,
    TeacherRatingSummaryResponse,
    TeacherRatingUpsertRequest,
)
from .types import ModerationStatus
from .utils import (
    apply_rating_comment_moderation,
    calculate_average_rating,
    ensure_comment_pending_for_moderation,
    extract_approved_public_comment,
    is_public_average_available,
    validate_moderation_decision,
)


async def find_teacher_rating(
    session: AsyncSession,
    teacher_id: UUID,
    student_id: UUID,
) -> TeacherRating | None:
    """
    Находит оценку преподавателя студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        student_id: UUID студента.

    Returns:
        TeacherRating | None: Найденная оценка или `None`.

    Notes:
        Пара `(teacher_id, student_id)` уникальна.

    Examples:
        >>> rating = await find_teacher_rating(session, teacher_id, student_id)
    """
    statement: Any = select(TeacherRating).where(
        TeacherRating.teacher_id == teacher_id,
        TeacherRating.student_id == student_id,
    )
    result: Any = await session.execute(statement)
    rating: TeacherRating | None = result.scalar_one_or_none()

    return rating


def clean_teacher_comment(comment: str | None) -> str | None:
    """
    Очищает комментарий к оценке преподавателя.

    Args:
        comment: Исходный комментарий или `None`.

    Returns:
        str | None: Очищенный непустой комментарий или `None`.

    Notes:
        Пустая строка после очистки считается отсутствием комментария.

    Examples:
        >>> clean_teacher_comment("  Отлично  ")
        'Отлично'
    """

    if comment is None:
        return None

    cleaned: str = comment.strip()

    return cleaned or None


async def ensure_student_can_rate_teacher(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
) -> User:
    """
    Проверяет право студента оценивать преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        teacher_id: UUID преподавателя.

    Returns:
        User: Найденный преподаватель.

    Raises:
        UnprocessableError: Если студент пытается оценить себя
            (`self_rating_forbidden`).
        ForbiddenError: Если роль не студент или нет записи в группе
            преподавателя (`rating_not_allowed`).
        NotFoundError: Если преподаватель не найден.

    Notes:
        Используется созданием и редактированием оценки.

    Examples:
        >>> teacher = await ensure_student_can_rate_teacher(session, actor, teacher_id)
    """

    if actor.id == teacher_id:
        raise UnprocessableError("Нельзя оценить самого себя.", code="self_rating_forbidden")

    if actor.role != UserRole.STUDENT.value:
        raise ForbiddenError()

    teacher: User = await get_teacher_target_or_404(session, teacher_id)
    allowed: bool = await student_can_rate_teacher(session, actor.id, teacher.id)

    if not allowed:
        raise ForbiddenError(
            "Оценивать можно только преподавателя своей группы.",
            code="rating_not_allowed",
        )

    return teacher


def apply_teacher_rating_comment_update(
    rating: TeacherRating,
    cleaned_comment: str | None,
    comment_provided: bool,
) -> None:
    """
    Применяет изменение комментария к существующей оценке.

    Args:
        rating: Изменяемая оценка.
        cleaned_comment: Очищенный новый комментарий или `None`.
        comment_provided: Был ли комментарий передан в запросе.

    Notes:
        Если комментарий не передан или не изменился, его статус модерации
        сохраняется. Новый текст отправляется на модерацию, очистка сбрасывает
        статус.

    Examples:
        >>> apply_teacher_rating_comment_update(rating, "Новый", True)
    """

    if not comment_provided or cleaned_comment == rating.comment:
        return

    rating.comment = cleaned_comment
    rating.moderated_by = None
    rating.moderated_at = None
    rating.moderation_reason = None

    if cleaned_comment is None:
        rating.comment_status = None

        rating.comment_is_public = False
    else:
        rating.comment_status = ModerationStatus.PENDING.value

        rating.comment_is_public = False


async def upsert_teacher_rating(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
    payload: TeacherRatingUpsertRequest,
) -> TeacherRatingResponse:
    """
    Создаёт или редактирует оценку преподавателя студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, учившийся или учащихся в группе преподавателя.
        teacher_id: UUID преподавателя.
        payload: Оценка 1–5 и необязательный комментарий.

    Returns:
        TeacherRatingResponse: Созданная или обновлённая оценка.

    Raises:
        UnprocessableError: Если студент пытается оценить себя
            (`self_rating_forbidden`) или пустой комментарий после очистки.
        ForbiddenError: Если роль не студент или нет записи в группе
            преподавателя (`rating_not_allowed`).
        NotFoundError: Если преподаватель не найден.

    Notes:
        Числовая оценка сохраняется сразу; новый/изменённый комментарий
        отправляется на модерацию (`comment_status = pending`,
        `comment_is_public = false`). Очистка комментария сбрасывает модерацию.

    Examples:
        >>> rating = await upsert_teacher_rating(session, actor, teacher_id, payload)
    """
    teacher: User = await ensure_student_can_rate_teacher(session, actor, teacher_id)
    cleaned_comment: str | None = clean_teacher_comment(payload.comment)
    comment_provided: bool = "comment" in payload.model_fields_set
    existing: TeacherRating | None = await find_teacher_rating(session, teacher.id, actor.id)

    if existing is None:
        detected_comment: str | None = cleaned_comment if comment_provided else None
        rating: TeacherRating = TeacherRating(
            teacher_id=teacher.id,
            student_id=actor.id,
            rating=payload.rating,
            comment=detected_comment,
            comment_status=ModerationStatus.PENDING.value if detected_comment is not None else None,
            comment_is_public=False,
        )
        session.add(rating)
        await session.commit()
        await session.refresh(rating)
        log_audit(
            AuditEvent.TEACHER_RATING_SUBMITTED,
            actor_id=actor.id,
            entity_type="teacher_rating",
            entity_id=rating.id,
            details={"teacher_id": str(rating.teacher_id), "rating": rating.rating},
        )

        return TeacherRatingResponse.model_validate(rating)

    existing.rating = payload.rating
    apply_teacher_rating_comment_update(existing, cleaned_comment, comment_provided)
    await session.commit()
    await session.refresh(existing)
    log_audit(
        AuditEvent.TEACHER_RATING_SUBMITTED,
        actor_id=actor.id,
        entity_type="teacher_rating",
        entity_id=existing.id,
        details={"teacher_id": str(existing.teacher_id), "rating": existing.rating},
    )

    return TeacherRatingResponse.model_validate(existing)


async def get_own_teacher_rating(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
) -> TeacherRatingResponse:
    """
    Возвращает собственную оценку студента для преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент.
        teacher_id: UUID преподавателя.

    Returns:
        TeacherRatingResponse: Оценка студента с статусом модерации комментария.

    Raises:
        NotFoundError: Если преподаватель или оценка не найдены.

    Notes:
        Доступно только студенту, выставившему оценку.

    Examples:
        >>> rating = await get_own_teacher_rating(session, actor, teacher_id)
    """

    if actor.role != UserRole.STUDENT.value:
        raise ForbiddenError()

    await get_teacher_target_or_404(session, teacher_id)
    rating: TeacherRating | None = await find_teacher_rating(session, teacher_id, actor.id)

    if rating is None:
        raise NotFoundError()

    return TeacherRatingResponse.model_validate(rating)


async def get_teacher_rating_summary(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
) -> TeacherRatingSummaryResponse:
    """
    Возвращает сводку оценок преподавателя с учётом роли смотрящего.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        teacher_id: UUID преподавателя.

    Returns:
        TeacherRatingSummaryResponse: Агрегаты, публичная средняя, одобренные
        комментарии и (для привилегированных ролей) оценки с авторами.

    Raises:
        NotFoundError: Если преподаватель не найден или вне области видимости.
        ForbiddenError: Если роль не может просматривать сводку.

    Notes:
        Публичная средняя показывается только при количестве оценок не меньше
        `TEACHER_RATING_MIN_COUNT`; преподаватель не видит имён и авторов.

    Examples:
        >>> summary = await get_teacher_rating_summary(session, actor, teacher_id)
    """
    teacher: User
    include_authors: bool
    teacher, include_authors = await ensure_teacher_summary_access(session, actor, teacher_id)
    statement: Any = (
        select(TeacherRating).where(TeacherRating.teacher_id == teacher.id).order_by(TeacherRating.created_at.desc())
    )
    result: Any = await session.execute(statement)
    ratings: list[TeacherRating] = list(result.scalars().all())
    values: list[int] = [item.rating for item in ratings]
    average: float | None = calculate_average_rating(values)
    minimum_count: int = settings.teacher_rating_min_count
    enough: bool = is_public_average_available(len(ratings), minimum_count)
    public_average: float | None = average if enough else None
    comments: list[str] = []

    for item in ratings:
        comment: str | None = extract_approved_public_comment(item)

        if comment is not None:
            comments.append(comment)

    visible_ratings: list[TeacherRatingResponse] = (
        [TeacherRatingResponse.model_validate(item) for item in ratings] if include_authors else []
    )

    return TeacherRatingSummaryResponse(
        teacher_id=teacher.id,
        ratings_count=len(ratings),
        average_rating=average,
        public_average_rating=public_average,
        enough_ratings=enough,
        min_ratings_count=minimum_count,
        approved_comments=comments,
        ratings=visible_ratings,
    )


async def moderate_teacher_rating(
    session: AsyncSession,
    actor: User,
    rating_id: UUID,
    payload: ModerationDecisionRequest,
) -> TeacherRatingResponse:
    """
    Применяет решение модератора к комментарию оценки преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или менеджер.
        rating_id: UUID оценки.
        payload: Решение и необязательная причина.

    Returns:
        TeacherRatingResponse: Обновлённая оценка.

    Raises:
        NotFoundError: Если оценка не найдена или вне видимой области модератора.
        ForbiddenError: Если роль не может модерировать комментарии.
        ConflictError: Если комментарий не находится на модерации
            (`rating_comment_not_pending`).
        UnprocessableError: Если при отклонении не указана причина
            (`moderation_reason_required`).

    Notes:
        Числовая оценка не меняется; при отказе комментарий скрывается.
        В outbox и аудит пишутся только безопасные поля без текста и имён.

    Examples:
        >>> rating = await moderate_teacher_rating(session, actor, rating_id, payload)
    """
    rating: TeacherRating = await get_teacher_rating_or_404(session, rating_id)
    await ensure_moderator_rating_access(session, actor, rating)
    ensure_comment_pending_for_moderation(rating)
    reason: str | None = validate_moderation_decision(payload.decision, payload.reason)
    now: datetime = datetime.now(UTC)
    apply_rating_comment_moderation(rating, payload.decision, actor.id, now, reason)
    audit_payload: dict[str, Any] = {
        "rating_id": str(rating.id),
        "teacher_id": str(rating.teacher_id),
        "decision": payload.decision.value,
        "reason": reason,
    }
    await add_outbox_event(
        session,
        event_type=TEACHER_RATING_MODERATED_EVENT_TYPE,
        payload=audit_payload,
    )
    log_audit(
        AuditEvent.TEACHER_RATING_MODERATED,
        actor_id=actor.id,
        entity_type="teacher_rating",
        entity_id=rating.id,
        details=audit_payload,
    )
    await session.commit()
    await session.refresh(rating)

    return TeacherRatingResponse.model_validate(rating)


__all__ = [
    "apply_teacher_rating_comment_update",
    "clean_teacher_comment",
    "ensure_student_can_rate_teacher",
    "find_teacher_rating",
    "get_own_teacher_rating",
    "get_teacher_rating_summary",
    "moderate_teacher_rating",
    "upsert_teacher_rating",
]
