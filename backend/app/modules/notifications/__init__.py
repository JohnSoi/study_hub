"""
Публичный API модуля notifications.
"""

import importlib
from typing import TYPE_CHECKING, Any

from .models import NotificationPreference, OutboxEvent, TelegramLink
from .schemas import (
    NotificationPreferenceItem,
    NotificationPreferenceResponse,
    NotificationPreferencesUpdateRequest,
    NotificationResponse,
    TelegramLinkCodeResponse,
)
from .services import add_outbox_event, has_outbox_event
from .telegram_services import confirm_telegram_link, issue_telegram_link_code, unlink_telegram_account
from .templates import render_notification
from .types import NotificationChannel, OutboxStatus
from .utils import build_push_data

if TYPE_CHECKING:
    from fastapi import APIRouter

    notifications_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует модули и роутер, избегая циклических зависимостей."""

    if name == "notifications_router":
        from .api import router

        return router

    if name == "outbox_services":
        return importlib.import_module(".outbox_services", __name__)

    if name == "process_outbox_events":
        from .outbox_services import process_outbox_events

        return process_outbox_events

    if name == "schedule_lesson_reminders":
        from .outbox_services import schedule_lesson_reminders

        return schedule_lesson_reminders

    if name == "run_notification_worker":
        from .worker import run_notification_worker

        return run_notification_worker

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "NotificationChannel",
    "NotificationPreference",
    "NotificationPreferenceItem",
    "NotificationPreferenceResponse",
    "NotificationPreferencesUpdateRequest",
    "NotificationResponse",
    "OutboxEvent",
    "OutboxStatus",
    "TelegramLink",
    "TelegramLinkCodeResponse",
    "add_outbox_event",
    "build_push_data",
    "confirm_telegram_link",
    "has_outbox_event",
    "issue_telegram_link_code",
    "notifications_router",
    "process_outbox_events",
    "render_notification",
    "run_notification_worker",
    "schedule_lesson_reminders",
    "unlink_telegram_account",
]
