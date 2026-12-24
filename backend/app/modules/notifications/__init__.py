"""
Публичный API модуля notifications.
"""

from .models import NotificationPreference, OutboxEvent, TelegramLink
from .types import NotificationChannel, OutboxStatus

__all__ = [
    "NotificationChannel",
    "NotificationPreference",
    "OutboxEvent",
    "OutboxStatus",
    "TelegramLink",
]
