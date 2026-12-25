"""
Перечисления модуля feedback.
"""

from enum import StrEnum


class ModerationStatus(StrEnum):
    """
    Статус модерации отзыва о курсе или комментария к оценке преподавателя.

    Notes:
        Публикация возможна только после перехода в `approved`.

    Examples:
        >>> ModerationStatus.APPROVED.value
        'approved'
    """

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ModerationDecision(StrEnum):
    """
    Решение модератора по отзыву или комментарию к оценке преподавателя.

    Notes:
        `approve` публикует текст, `reject` скрывает его с указанием причины.

    Examples:
        >>> ModerationDecision.APPROVE.value
        'approve'
    """

    APPROVE = "approve"
    REJECT = "reject"
