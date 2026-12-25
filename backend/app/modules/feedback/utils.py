"""
Вспомогательные функции модуля feedback: средние оценки и аудит модерации.
"""

import logging
from collections.abc import Sequence
from datetime import datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any
from uuid import UUID

from app.core import ConflictError, UnprocessableError, settings

from .consts import AVERAGE_ROUND_DIGITS, MODERATION_STATUS_APPROVED, PUBLIC_AUTHOR_FALLBACK_NAME
from .models import Review, TeacherRating
from .types import ModerationDecision, ModerationStatus

audit_logger = logging.getLogger("studyhub.audit")


def calculate_average_rating(values: Sequence[int]) -> float | None:
    """
    Вычисляет среднюю оценку с банковским округлением до двух знаков.

    Args:
        values: Последовательность оценок 1–5.

    Returns:
        float | None: Средняя оценка или `None`, если значений нет.

    Notes:
        Округление выполняется через `Decimal` c `ROUND_HALF_EVEN`, без
        накопления ошибок плавающей точки.

    Examples:
        >>> calculate_average_rating([5, 4])
        4.5
    """

    if not values:
        return None

    total: Decimal = Decimal(sum(values))
    average: Decimal = (total / Decimal(len(values))).quantize(
        Decimal(f"1e-{AVERAGE_ROUND_DIGITS}"),
        rounding=ROUND_HALF_EVEN,
    )

    return float(average)


def is_public_average_available(ratings_count: int, minimum_count: int | None = None) -> bool:
    """
    Проверяет, достаточно ли оценок для показа публичной средней.

    Args:
        ratings_count: Количество оценок преподавателя.
        minimum_count: Необязательный порог; по умолчанию `TEACHER_RATING_MIN_COUNT`.

    Returns:
        bool: `True`, если оценок не меньше порога.

    Notes:
        До достижения порога публичная средняя не раскрывается.

    Examples:
        >>> is_public_average_available(5, 5)
        True
    """
    threshold: int = minimum_count if minimum_count is not None else settings.teacher_rating_min_count

    return ratings_count >= threshold


def public_review_author_name(review: Review) -> str:
    """
    Возвращает безопасное отображаемое имя автора публичного отзыва.

    Args:
        review: ORM-модель отзыва.

    Returns:
        str: Имя автора или `Студент`, если автор обезличен/имя пустое.

    Notes:
        Обезличенный отзыв (`author_user_id IS NULL`) всегда показывается как
        `Студент`.

    Examples:
        >>> public_review_author_name(review)
        'Иван'
    """

    if review.author_user_id is None or not review.author_name.strip():
        return PUBLIC_AUTHOR_FALLBACK_NAME

    return review.author_name.strip()


def validate_moderation_decision(decision: ModerationDecision, reason: str | None) -> str | None:
    """
    Проверяет решение модератора и причину отклонения.

    Args:
        decision: Решение `approve` или `reject`.
        reason: Причина решения или `None`.

    Returns:
        str | None: Очищенная причина или `None`.

    Raises:
        UnprocessableError: Если при отклонении не указана причина
            (`moderation_reason_required`).

    Notes:
        Причина отклонения обязательна; при одобрении необязательна.

    Examples:
        >>> validate_moderation_decision(ModerationDecision.APPROVE, None) is None
        True
    """
    cleaned: str | None = reason.strip() if reason is not None and reason.strip() else None

    if decision == ModerationDecision.REJECT and cleaned is None:
        raise UnprocessableError("Для отклонения нужна причина.", code="moderation_reason_required")

    return cleaned


def ensure_comment_pending_for_moderation(rating: TeacherRating) -> None:
    """
    Проверяет, что комментарий оценки находится на модерации.

    Args:
        rating: ORM-модель оценки преподавателя.

    Raises:
        ConflictError: Если комментария нет или он не в статусе `pending`
            (`rating_comment_not_pending`).

    Notes:
        Модерировать можно только ожидающий комментарий.

    Examples:
        >>> ensure_comment_pending_for_moderation(rating)
    """

    if not rating.comment or rating.comment_status != ModerationStatus.PENDING.value:
        raise ConflictError("Комментарий не находится на модерации.", code="rating_comment_not_pending")


def apply_review_moderation(
    review: Review,
    decision: ModerationDecision,
    actor_id: UUID,
    moderated_at: datetime,
    reason: str | None,
) -> None:
    """
    Применяет решение модератора к отзыву о курсе.

    Args:
        review: Изменяемый отзыв.
        decision: Решение `approve` или `reject`.
        actor_id: UUID модератора.
        moderated_at: Время решения (UTC).
        reason: Очищенная причина или `None`.

    Notes:
        При одобрении выставляется `is_public = true`; при отклонении —
        `status = rejected` и `is_public = false`.

    Examples:
        >>> apply_review_moderation(review, ModerationDecision.APPROVE, actor.id, now, None)
    """
    approved: bool = decision == ModerationDecision.APPROVE
    review.status = MODERATION_STATUS_APPROVED if approved else ModerationStatus.REJECTED.value
    review.is_public = approved
    review.moderated_by = actor_id
    review.moderated_at = moderated_at
    review.moderation_reason = reason


def apply_rating_comment_moderation(
    rating: TeacherRating,
    decision: ModerationDecision,
    actor_id: UUID,
    moderated_at: datetime,
    reason: str | None,
) -> None:
    """
    Применяет решение модератора к комментарию оценки преподавателя.

    Args:
        rating: Изменяемая оценка.
        decision: Решение `approve` или `reject`.
        actor_id: UUID модератора.
        moderated_at: Время решения (UTC).
        reason: Очищенная причина или `None`.

    Notes:
        Числовая оценка не меняется; публикуется или скрывается только текст.

    Examples:
        >>> apply_rating_comment_moderation(rating, ModerationDecision.APPROVE, actor.id, now, None)
    """
    approved: bool = decision == ModerationDecision.APPROVE
    rating.comment_status = MODERATION_STATUS_APPROVED if approved else ModerationStatus.REJECTED.value
    rating.comment_is_public = approved
    rating.moderated_by = actor_id
    rating.moderated_at = moderated_at
    rating.moderation_reason = reason


def log_moderation_audit(event: str, payload: dict[str, Any]) -> None:
    """
    Пишет безопасную запись аудита модерации без текста и имён.

    Args:
        event: Имя события (`review.moderated` или `teacher_rating.moderated`).
        payload: Безопасные поля (идентификаторы, решение, причина).

    Notes:
        Вызывается после успешного решения; содержимое отзыва и автор в
        запись не попадают.

    Examples:
        >>> log_moderation_audit("review.moderated", {"review_id": "..."})
    """
    audit_logger.info(event, extra={"event": event, "details": payload})


def extract_approved_public_comment(rating: TeacherRating) -> str | None:
    """
    Возвращает одобренный публичный комментарий оценки или `None`.

    Args:
        rating: ORM-модель оценки преподавателя.

    Returns:
        str | None: Текст комментария, если он одобрен и публичен.

    Notes:
        Отклонённые и неодобренные комментарии скрываются.

    Examples:
        >>> extract_approved_public_comment(rating)
    """

    if not rating.comment or not rating.comment_is_public:
        return None

    if rating.comment_status != MODERATION_STATUS_APPROVED:
        return None

    return rating.comment


__all__ = [
    "apply_rating_comment_moderation",
    "apply_review_moderation",
    "calculate_average_rating",
    "ensure_comment_pending_for_moderation",
    "extract_approved_public_comment",
    "is_public_average_available",
    "log_moderation_audit",
    "public_review_author_name",
    "validate_moderation_decision",
]
