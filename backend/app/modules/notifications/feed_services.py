"""
Сервис ленты уведомлений пользователя модуля notifications.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity import User

from .consts import DELIVERY_RESULTS_KEY, DELIVERY_SENT
from .models import OutboxEvent
from .schemas import NotificationResponse
from .templates import render_notification
from .types import NotificationChannel, OutboxStatus


def extract_user_delivered_channels(payload: dict[str, Any], user_id: str) -> list[NotificationChannel]:
    """
    Извлекает каналы, по которым уведомление реально доставлено пользователю.

    Args:
        payload: Payload обработанного outbox-события.
        user_id: Строковый UUID пользователя.

    Returns:
        list[NotificationChannel]: Каналы с результатом `sent` для пользователя.

    Notes:
        Порядок каналов фиксирован: `push`, `email`, `telegram`.

    Examples:
        >>> channels = extract_user_delivered_channels(payload, str(user.id))
    """
    deliveries: Any = payload.get(DELIVERY_RESULTS_KEY)
    sent: set[str] = set()

    if isinstance(deliveries, list):
        for item in deliveries:
            if isinstance(item, dict) and item.get("user_id") == user_id and item.get("result") == DELIVERY_SENT:
                sent.add(str(item.get("channel")))

    channels: list[NotificationChannel] = []

    for channel in (NotificationChannel.PUSH, NotificationChannel.EMAIL, NotificationChannel.TELEGRAM):
        if channel.value in sent:
            channels.append(channel)

    return channels


async def list_user_notifications(
    session: AsyncSession,
    actor: User,
    limit: int = 20,
) -> list[NotificationResponse]:
    """
    Возвращает последние доставленные уведомления пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        limit: Максимальное число записей ленты.

    Returns:
        list[NotificationResponse]: Элементы ленты `NotificationResponse`, от новых к старым.

    Notes:
        В ленту попадают только обработанные события, по которым именно этому
        пользователю было отправлено хотя бы одно уведомление; авторы и
        служебные данные не раскрываются.

    Examples:
        >>> notifications = await list_user_notifications(session, actor)
    """

    actor_id: str = str(actor.id)
    statement: Any = (
        select(OutboxEvent)
        .where(
            OutboxEvent.status == OutboxStatus.DELIVERED.value,
            OutboxEvent.payload[DELIVERY_RESULTS_KEY].contains([{"user_id": actor_id, "result": DELIVERY_SENT}]),
        )
        .order_by(OutboxEvent.created_at.desc())
        .limit(limit)
    )
    result: Any = await session.execute(statement)
    events: list[OutboxEvent] = list(result.scalars().all())
    items: list[NotificationResponse] = []

    for event in events:
        payload: dict[str, Any] = dict(event.payload or {})
        channels: list[NotificationChannel] = extract_user_delivered_channels(payload, actor_id)

        if not channels:
            continue

        title, body = render_notification(event.event_type, actor.locale, payload)
        items.append(
            NotificationResponse(
                id=str(event.id),
                event_type=event.event_type,
                title=title,
                body=body,
                channels=channels,
                created_at=event.created_at,
                processed_at=event.processed_at,
            )
        )

    return items


__all__ = [
    "extract_user_delivered_channels",
    "list_user_notifications",
]
