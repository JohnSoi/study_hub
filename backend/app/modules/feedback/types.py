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
