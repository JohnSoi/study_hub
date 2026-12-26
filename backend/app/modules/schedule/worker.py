"""
Фоновая задача проверки отсутствующих онлайн-ссылок у занятий.
"""

import asyncio
import logging

from app.core import async_session_factory, record_background_error, settings

from .services import process_missing_meeting_links

logger = logging.getLogger(__name__)


async def run_meeting_link_worker() -> None:
    """
    Периодически проверяет онлайн-занятия без опубликованной ссылки.

    Notes:
        Запускается в lifespan FastAPI. Для занятий, до старта которых осталось
        не больше `meeting_link_lead_minutes`, пишет событие
        `lesson.meeting_link_missing` в outbox без дублей. Интервал берётся из
        `MEETING_LINK_CHECK_INTERVAL_SECONDS`.

    Examples:
        >>> task = asyncio.create_task(run_meeting_link_worker())
    """
    interval_seconds: int = max(1, settings.meeting_link_check_interval_seconds)

    while True:
        try:
            async with async_session_factory() as session:
                await process_missing_meeting_links(session)
        except asyncio.CancelledError:
            raise
        except Exception:
            record_background_error("meeting_link_worker")
            logger.exception("studyhub.meeting_link_worker_error")

        await asyncio.sleep(interval_seconds)


__all__ = ["run_meeting_link_worker"]
