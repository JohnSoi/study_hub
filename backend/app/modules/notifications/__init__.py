"""
Публичный API модуля notifications.
"""

from .models import NotificationPreference, OutboxEvent, TelegramLink
from .services import add_outbox_event, has_outbox_event
from .types import NotificationChannel, OutboxStatus

__all__ = [
    "NotificationChannel",
    "NotificationPreference",
    "OutboxEvent",
    "OutboxStatus",
    "TelegramLink",
    "add_outbox_event",
    "has_outbox_event",
]
