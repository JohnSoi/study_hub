"""
Сервисы модуля notifications: запись событий в transactional outbox.
"""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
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


async def has_outbox_event(
    session: AsyncSession,
    *,
    event_type: str,
    payload_key: str,
    payload_value: str,
) -> bool:
    """
    Проверяет наличие outbox-события по типу и значению поля payload.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event_type: Тип события.
        payload_key: Имя ключа в JSONB payload.
        payload_value: Ожидаемое строковое значение.

    Returns:
        bool: `True`, если такое событие уже записано.

    Notes:
        Используется для предотвращения дублирования уведомлений
        (например, `lesson.meeting_link_missing`).

    Examples:
        >>> exists = await has_outbox_event(
        ...     session,
        ...     event_type="lesson.meeting_link_missing",
        ...     payload_key="lesson_id",
        ...     payload_value=str(lesson.id),
        ... )
    """
    statement: Any = (
        select(OutboxEvent.id)
        .where(
            OutboxEvent.event_type == event_type,
            OutboxEvent.payload[payload_key].astext == payload_value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


__all__ = ["add_outbox_event", "has_outbox_event"]
