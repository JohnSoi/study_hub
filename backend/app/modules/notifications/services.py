"""
Сервисы модуля notifications: запись событий в transactional outbox.
"""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from .models import OutboxEvent
from .types import OutboxStatus


async def add_outbox_event(
    session: AsyncSession,
    *,
    event_type: str,
    payload: dict[str, Any],
) -> OutboxEvent:
    """
    Добавляет доменное событие в outbox в текущей транзакции.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event_type: Имя доменного события (например, `branch.closing_blocked`).
        payload: Безопасная полезная нагрузка без персональных данных и секретов.

    Returns:
        OutboxEvent: Созданная запись outbox (ещё не закоммиченная).

    Notes:
        Метод выполняет `flush`, но не `commit`: событие фиксируется в той же
        транзакции, что и изменение данных, вызывающим слоем.

    Examples:
        >>> event = await add_outbox_event(session, event_type="branch.closing_blocked", payload={"branch_id": "..."})
    """
    now: datetime = datetime.now(UTC)
    event: OutboxEvent = OutboxEvent(
        event_type=event_type,
        payload=dict(payload),
        status=OutboxStatus.PENDING.value,
        attempts=0,
        available_at=now,
    )
    session.add(event)
    await session.flush()

    return event


__all__ = ["add_outbox_event"]
