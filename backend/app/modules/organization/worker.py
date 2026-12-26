"""
Фоновая задача обработки наступивших дат закрытия филиалов.
"""

import asyncio
import logging

from app.core import async_session_factory, record_background_error, settings

from .services import process_due_branch_closures

logger = logging.getLogger(__name__)


async def run_branch_closure_worker() -> None:
    """
    Периодически проверяет филиалы с наступившей датой закрытия.

    Notes:
        Запускается в lifespan FastAPI; при наличии активных групп или
        преподавателей закрытие отменяется, а в outbox пишется событие
        `branch.closing_blocked`. Интервал берётся из
        `BRANCH_CLOSURE_CHECK_INTERVAL_SECONDS`.

    Examples:
        >>> task = asyncio.create_task(run_branch_closure_worker())
    """
    interval_seconds: int = max(1, settings.branch_closure_check_interval_seconds)

    while True:
        try:
            async with async_session_factory() as session:
                await process_due_branch_closures(session)
        except asyncio.CancelledError:
            raise
        except Exception:
            record_background_error("branch_closure_worker")
            logger.exception("studyhub.branch_closure_worker_error")

        await asyncio.sleep(interval_seconds)


__all__ = ["run_branch_closure_worker"]
