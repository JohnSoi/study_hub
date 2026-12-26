"""
Сервисы отзывов о курсах и их модерации модуля feedback.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditEvent, ForbiddenError, NotFoundError, UnprocessableError, UserRole, log_audit
from app.modules.identity import User
from app.modules.notifications import add_outbox_event
from app.modules.organization import resolve_visible_branches

from .access import (
    course_visible_in_branches,
    ensure_moderator_review_access,
    get_course_for_review_or_404,
    get_review_or_404,
    student_has_course_record,
)
from .consts import (
    MODERATION_STATUS_APPROVED,
    PUBLIC_AUTHOR_FALLBACK_NAME,
    REVIEW_MODERATED_EVENT_TYPE,
)
from .models import Review
from .schemas import ModerationDecisionRequest, ReviewCreateRequest, ReviewResponse
from .types import ModerationStatus
from .utils import (
    apply_review_moderation,
    validate_moderation_decision,
)


async def create_course_review(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
    payload: ReviewCreateRequest,
) -> ReviewResponse:
    """
    Создаёт отзыв студента о курсе в статусе `pending`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент с записью хотя бы в одной группе курса.
        course_id: UUID курса.
        payload: Оценка 1–5 и текст отзыва.

    Returns:
        ReviewResponse: Созданный отзыв в статусе `pending`.

    Raises:
        ForbiddenError: Если пользователь не студент или не имеет записи
            на курс (`course_record_required`).
        NotFoundError: Если курс не найден.
        UnprocessableError: Если текст отзыва пуст.

    Notes:
        Отзыв не публикуется до одобрения модератором; автор сохраняется
        в поле `author_name`.

    Examples:
        >>> review = await create_course_review(session, actor, course_id, payload)
    """

    if actor.role != UserRole.STUDENT.value:
        raise ForbiddenError()

    await get_course_for_review_or_404(session, course_id)
    allowed: bool = await student_has_course_record(session, actor.id, course_id)

    if not allowed:
        raise ForbiddenError(
            "Оставить отзыв может студент с записью на курс.",
            code="course_record_required",
        )

    text: str = payload.text.strip()

    if not text:
        raise UnprocessableError("Текст отзыва не может быть пустым.", code="invalid_review_text")

    author_name: str = (
        actor.full_name.strip() if actor.full_name and actor.full_name.strip() else PUBLIC_AUTHOR_FALLBACK_NAME
    )
    review: Review = Review(
        course_id=course_id,
        author_user_id=actor.id,
        author_name=author_name,
        rating=payload.rating,
        text=text,
        status=ModerationStatus.PENDING.value,
        is_public=False,
    )
    session.add(review)
    await session.commit()
    await session.refresh(review)
    log_audit(
        AuditEvent.REVIEW_SUBMITTED,
        actor_id=actor.id,
        entity_type="review",
        entity_id=review.id,
        details={"course_id": str(review.course_id), "rating": review.rating},
    )

    return ReviewResponse.model_validate(review)


async def list_course_reviews(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
) -> list[ReviewResponse]:
    """
    Возвращает отзывы курса с учётом роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        course_id: UUID курса.

    Returns:
        list[ReviewResponse]: Отзывы курса от новых к старым.

    Raises:
        NotFoundError: Если курс не найден или вне видимой области модератора.
        ForbiddenError: Если роль не имеет доступа к списку отзывов.

    Notes:
        Студент видит только свои отзывы; администратор — все; директор и
        менеджер — отзывы курсов видимых филиалов.

    Examples:
        >>> reviews = await list_course_reviews(session, actor, course_id)
    """
    await get_course_for_review_or_404(session, course_id)
    statement: Any = select(Review).where(Review.course_id == course_id)

    if actor.role == UserRole.STUDENT.value:
        statement = statement.where(Review.author_user_id == actor.id)
    elif actor.role in {UserRole.DIRECTOR.value, UserRole.MANAGER.value}:
        scope = await resolve_visible_branches(session, actor)

        if not await course_visible_in_branches(session, course_id, scope.visible):
            raise NotFoundError()
    elif actor.role != UserRole.ADMIN.value:
        raise ForbiddenError()

    statement = statement.order_by(Review.created_at.desc())
    result: Any = await session.execute(statement)

    return [ReviewResponse.model_validate(item) for item in result.scalars().all()]


async def moderate_review(
    session: AsyncSession,
    actor: User,
    review_id: UUID,
    payload: ModerationDecisionRequest,
) -> ReviewResponse:
    """
    Применяет решение модератора к отзыву о курсе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или менеджер.
        review_id: UUID отзыва.
        payload: Решение и необязательная причина.

    Returns:
        ReviewResponse: Обновлённый отзыв.

    Raises:
        NotFoundError: Если отзыв не найден или вне видимой области модератора.
        ForbiddenError: Если роль не может модерировать отзывы.
        UnprocessableError: Если при отклонении не указана причина
            (`moderation_reason_required`).

    Notes:
        При одобрении выставляется `is_public = true`; при отклонении — скрытие.
        В outbox и аудит пишутся только безопасные поля без текста и имени.

    Examples:
        >>> review = await moderate_review(session, actor, review_id, payload)
    """
    review: Review = await get_review_or_404(session, review_id)
    await ensure_moderator_review_access(session, actor, review)
    reason: str | None = validate_moderation_decision(payload.decision, payload.reason)
    now: datetime = datetime.now(UTC)
    apply_review_moderation(review, payload.decision, actor.id, now, reason)
    audit_payload: dict[str, Any] = {
        "review_id": str(review.id),
        "course_id": str(review.course_id),
        "decision": payload.decision.value,
        "reason": reason,
    }
    await add_outbox_event(
        session,
        event_type=REVIEW_MODERATED_EVENT_TYPE,
        payload=audit_payload,
    )
    log_audit(
        AuditEvent.REVIEW_MODERATED,
        actor_id=actor.id,
        entity_type="review",
        entity_id=review.id,
        details=audit_payload,
    )
    await session.commit()
    await session.refresh(review)

    return ReviewResponse.model_validate(review)


async def list_approved_public_reviews(session: AsyncSession, course_id: UUID | None = None) -> list[Review]:
    """
    Возвращает одобренные публичные отзывы для публичного каталога.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: Необязательный фильтр по курсу.

    Returns:
        list[Review]: Отзывы в статусе `approved` с `is_public = true`.

    Notes:
        Неодобренные и скрытые отзывы в выдачу не попадают.

    Examples:
        >>> reviews = await list_approved_public_reviews(session, course_id)
    """
    statement: Any = select(Review).where(
        Review.status == MODERATION_STATUS_APPROVED,
        Review.is_public.is_(True),
    )

    if course_id is not None:
        statement = statement.where(Review.course_id == course_id)

    statement = statement.order_by(Review.created_at.desc())
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


__all__ = [
    "create_course_review",
    "list_approved_public_reviews",
    "list_course_reviews",
    "moderate_review",
]
