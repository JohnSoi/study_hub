"""
Сервис очереди модерации модуля feedback.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity import User

from .access import (
    list_pending_rating_comments_for_actor,
    list_pending_reviews_for_actor,
)
from .models import Review, TeacherRating
from .schemas import (
    ModerationQueueResponse,
    ModerationQueueReview,
    ModerationQueueTeacherRating,
)
from .types import ModerationStatus


def build_queue_review(review: Review) -> ModerationQueueReview:
    """
    Собирает элемент очереди модерации из отзыва о курсе.

    Args:
        review: ORM-модель отзыва.

    Returns:
        ModerationQueueReview: Элемент очереди модерации.

    Notes:
        Используется очередью `GET /moderation/queue`.

    Examples:
        >>> item = build_queue_review(review)
    """
    return ModerationQueueReview(
        id=review.id,
        course_id=review.course_id,
        author_user_id=review.author_user_id,
        author_name=review.author_name,
        rating=review.rating,
        text=review.text,
        status=ModerationStatus(review.status),
        created_at=review.created_at,
    )


def build_queue_rating(rating: TeacherRating) -> ModerationQueueTeacherRating:
    """
    Собирает элемент очереди модерации из комментария к оценке.

    Args:
        rating: ORM-модель оценки преподавателя.

    Returns:
        ModerationQueueTeacherRating: Элемент очереди модерации.

    Notes:
        Используется очередью `GET /moderation/queue`.

    Examples:
        >>> item = build_queue_rating(rating)
    """
    return ModerationQueueTeacherRating(
        id=rating.id,
        teacher_id=rating.teacher_id,
        student_id=rating.student_id,
        rating=rating.rating,
        comment=rating.comment,
        comment_status=ModerationStatus(rating.comment_status) if rating.comment_status is not None else None,
        created_at=rating.created_at,
    )


async def get_moderation_queue(session: AsyncSession, actor: User) -> ModerationQueueResponse:
    """
    Возвращает очередь модерации в видимой области модератора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или менеджер.

    Returns:
        ModerationQueueResponse: Ожидающие отзывы и комментарии к оценкам.

    Raises:
        ForbiddenError: Если роль не может модерировать (проверяется в API).

    Notes:
        Включаются только отзывы в статусе `pending` и комментарии в статусе
        `pending`; область ограничена видимыми филиалами модератора.

    Examples:
        >>> queue = await get_moderation_queue(session, actor)
    """
    pending_reviews: list[Review] = await list_pending_reviews_for_actor(session, actor)
    pending_ratings: list[TeacherRating] = await list_pending_rating_comments_for_actor(session, actor)

    return ModerationQueueResponse(
        reviews=[build_queue_review(review) for review in pending_reviews],
        teacher_ratings=[build_queue_rating(rating) for rating in pending_ratings],
    )


__all__ = [
    "build_queue_rating",
    "build_queue_review",
    "get_moderation_queue",
]
