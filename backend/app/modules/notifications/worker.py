"""
Фоновая задача обработки уведомлений и напоминаний о занятиях.
"""

import asyncio
import logging

from app.core import async_session_factory, record_background_error, settings

from .outbox_services import process_outbox_events, schedule_lesson_reminders

logger = logging.getLogger(__name__)


async def run_notification_worker() -> None:
    """
    Периодически ставит напоминания и доставляет события outbox.

    Notes:
        Запускается в lifespan FastAPI; интервал задаётся
        `NOTIFICATION_WORKER_INTERVAL_SECONDS`. При остановке отменяется
        приложением. Ошибки логируются без персональных данных.

    Examples:
        >>> task = asyncio.create_task(run_notification_worker())
    """
    interval_seconds: int = max(1, settings.notification_worker_interval_seconds)

    while True:
        try:
            async with async_session_factory() as session:
                await schedule_lesson_reminders(session)
                await process_outbox_events(session)
        except asyncio.CancelledError:
            raise
        except Exception:
            record_background_error("notification_worker")
            logger.exception("studyhub.notification_worker_error")

        await asyncio.sleep(interval_seconds)


__all__ = ["run_notification_worker"]
