"""
Перечисления модуля notifications.
"""

from enum import StrEnum


class OutboxStatus(StrEnum):
    """
    Статус доставки события transactional outbox.

    Notes:
        После исчерпания попыток событие получает статус `failed`.

    Examples:
        >>> OutboxStatus.PENDING.value
        'pending'
    """

    PENDING = "pending"
    PROCESSING = "processing"
    DELIVERED = "delivered"
    FAILED = "failed"


class NotificationChannel(StrEnum):
    """
    Канал доставки уведомления.

    Notes:
        Выбор каналов хранится в `notification_preferences`.

    Examples:
        >>> NotificationChannel.EMAIL.value
        'email'
    """

    PUSH = "push"
    EMAIL = "email"
    TELEGRAM = "telegram"
