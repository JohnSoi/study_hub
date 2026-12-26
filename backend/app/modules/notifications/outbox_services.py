"""
Воркер transactional outbox модуля notifications: доставка, ретраи и напоминания.
"""

import logging
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditActorType,
    AuditEvent,
    log_audit,
    record_notification_delivery,
    set_outbox_lag_seconds,
    settings,
)
from app.modules.identity import User, UserDevice, get_user_by_id

from .channels import deliver_email, deliver_push, deliver_telegram
from .consts import (
    DELIVERY_DISABLED,
    DELIVERY_FAILED,
    DELIVERY_RESULTS_KEY,
    DELIVERY_SENT,
    DELIVERY_SKIPPED,
    LESSON_REMINDER_EVENT_TYPE,
    OUTBOX_BATCH_LIMIT,
)
from .models import OutboxEvent
from .preferences_services import is_channel_enabled_for_event, load_preferences_map
from .recipients import resolve_event_recipient_ids
from .services import add_outbox_event, has_outbox_event
from .telegram_services import load_active_telegram_chats
from .templates import render_notification
from .types import NotificationChannel, OutboxStatus
from .utils import build_push_data

logger = logging.getLogger(__name__)


async def load_active_fcm_tokens(
    session: AsyncSession,
    user_ids: set[UUID],
) -> dict[UUID, list[str]]:
    """
    Загружает активные FCM-токены устройств пользователей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_ids: Множество UUID пользователей.

    Returns:
        dict[UUID, list[str]]: Карта `user_id -> список FCM-токенов`.

    Notes:
        Учитываются только не отозванные устройства с непустым `fcm_token`.

    Examples:
        >>> tokens = await load_active_fcm_tokens(session, user_ids)
    """

    if not user_ids:
        return {}

    statement: Any = select(UserDevice.user_id, UserDevice.fcm_token).where(
        UserDevice.user_id.in_(user_ids),
        UserDevice.revoked_at.is_(None),
        UserDevice.fcm_token.is_not(None),
    )
    result: Any = await session.execute(statement)
    tokens: dict[UUID, list[str]] = {}

    for user_id, fcm_token in result.all():
        if fcm_token:
            tokens.setdefault(user_id, []).append(str(fcm_token))

    return tokens


async def run_channel_transport(operation: Callable[[], Awaitable[bool]]) -> str:
    """
    Выполняет транспорт канала с безопасной обработкой ошибок.

    Args:
        operation: Корутина отправки, возвращающая признак успеха.

    Returns:
        str: `sent` при успехе, `failed` при ошибке или отказе транспорта.

    Notes:
        Текст исключения не сохраняется, чтобы не раскрыть ПД и секреты.

    Examples:
        >>> result = await run_channel_transport(lambda: deliver_email("a@b.c", "Тема", "Текст"))
    """

    try:
        sent: bool = await operation()
    except Exception:
        return DELIVERY_FAILED

    return DELIVERY_SENT if sent else DELIVERY_FAILED


async def deliver_channel(
    channel: NotificationChannel,
    user: User,
    title: str,
    body: str,
    fcm_tokens: list[str],
    telegram_chat: str | None,
    push_data: dict[str, str] | None = None,
) -> str:
    """
    Доставляет уведомление пользователю по одному каналу.

    Args:
        channel: Канал доставки.
        user: Пользователь-получатель.
        title: Заголовок уведомления.
        body: Текст уведомления.
        fcm_tokens: Список активных FCM-токенов устройства пользователя.
        telegram_chat: Идентификатор привязанного Telegram-чата или `None`.
        push_data: Безопасные data-поля FCM-перехода (`type`, `entity_id`).

    Returns:
        str: Результат доставки (`sent`, `failed` или `skipped`).

    Notes:
        При отсутствии адресата для канала возвращается `skipped` без ошибки;
        ошибка транспорта фиксируется как `failed` без текста исключения.

    Examples:
        >>> result = await deliver_channel(NotificationChannel.EMAIL, user, "Тема", "Текст", [], None)
    """

    if channel == NotificationChannel.PUSH:
        if not fcm_tokens:
            return DELIVERY_SKIPPED

        return await run_channel_transport(lambda: deliver_push(fcm_tokens, title, body, data=push_data))

    if channel == NotificationChannel.EMAIL:
        if not user.email:
            return DELIVERY_SKIPPED

        email: str = user.email

        return await run_channel_transport(lambda: deliver_email(email, title, body))

    if not telegram_chat:
        return DELIVERY_SKIPPED

    return await run_channel_transport(lambda: deliver_telegram(telegram_chat, f"{title}\n{body}"))


async def deliver_to_user(
    user: User,
    event_type: str,
    title: str,
    body: str,
    preferences: dict[tuple[UUID, str, str], bool],
    fcm_tokens: list[str],
    telegram_chat: str | None,
    push_data: dict[str, str] | None = None,
) -> tuple[list[dict[str, str]], bool]:
    """
    Доставляет уведомление одному пользователю на все разрешённые каналы.

    Args:
        user: Пользователь-получатель.
        event_type: Тип доменного события.
        title: Заголовок уведомления.
        body: Текст уведомления.
        preferences: Карта предпочтений получателей.
        fcm_tokens: Активные FCM-токены устройств пользователя.
        telegram_chat: Активный чат Telegram или `None`.
        push_data: Безопасные data-поля FCM-перехода.

    Returns:
        tuple[list[dict[str, str]], bool]: Записи о доставках и признак наличия
        хотя бы одной ошибки доставки.

    Notes:
        Отключённые каналы получают результат `disabled` и не отправляются;
        обязательные события игнорируют отключение.

    Examples:
        >>> records, failed = await deliver_to_user(user, "lesson.reminder", "Тема", "Текст", {}, [], None)
    """

    records: list[dict[str, str]] = []
    failed: bool = False

    for channel in (NotificationChannel.PUSH, NotificationChannel.EMAIL, NotificationChannel.TELEGRAM):
        user_id: UUID = user.id
        enabled: bool = is_channel_enabled_for_event(preferences, user_id, event_type, channel.value)

        if not enabled:
            records.append({"user_id": str(user_id), "channel": channel.value, "result": DELIVERY_DISABLED})
            record_notification_delivery(channel.value, DELIVERY_DISABLED)
            continue

        result: str = await deliver_channel(
            channel,
            user,
            title,
            body,
            fcm_tokens,
            telegram_chat,
            push_data=push_data,
        )
        records.append({"user_id": str(user_id), "channel": channel.value, "result": result})
        record_notification_delivery(channel.value, result)

        if result == DELIVERY_FAILED:
            failed = True

    return records, failed


async def deliver_event_to_recipients(
    session: AsyncSession,
    event: OutboxEvent,
) -> tuple[list[dict[str, str]], bool]:
    """
    Доставляет событие всем его получателям по разрешённым каналам.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event: Обрабатываемое outbox-событие.

    Returns:
        tuple[list[dict[str, str]], bool]: Записи о доставках и признак ошибки.

    Notes:
        Получатели, предпочтения, FCM-токены и Telegram-чаты загружаются
        пакетно; неактивные пользователи пропускаются.

    Examples:
        >>> deliveries, failed = await deliver_event_to_recipients(session, event)
    """
    payload: dict[str, Any] = dict(event.payload or {})
    push_data: dict[str, str] = build_push_data(event.event_type, payload)
    recipient_ids: set[UUID] = await resolve_event_recipient_ids(session, event.event_type, payload)
    active_ids: set[UUID] = set()
    users: dict[UUID, User] = {}

    for user_id in sorted(recipient_ids, key=str):
        user: User | None = await get_user_by_id(session, user_id)

        if user is not None and user.is_active:
            users[user_id] = user
            active_ids.add(user_id)

    preferences: dict[tuple[UUID, str, str], bool] = await load_preferences_map(
        session,
        active_ids,
        event.event_type,
    )
    fcm_tokens: dict[UUID, list[str]] = await load_active_fcm_tokens(session, active_ids)
    telegram_chats: dict[UUID, str] = await load_active_telegram_chats(session, active_ids)
    deliveries: list[dict[str, str]] = []
    failed: bool = False

    for user_id in sorted(active_ids, key=str):
        user = users[user_id]
        title, body = render_notification(event.event_type, user.locale, payload)
        records, user_failed = await deliver_to_user(
            user,
            event.event_type,
            title,
            body,
            preferences,
            fcm_tokens.get(user_id, []),
            telegram_chats.get(user_id),
            push_data=push_data,
        )
        deliveries.extend(records)

        if user_failed:
            failed = True

    return deliveries, failed


def compute_retry_delay_seconds(attempts: int) -> int:
    """
    Вычисляет экспоненциальную задержку повторной попытки доставки.

    Args:
        attempts: Количество уже выполненных попыток (начиная с 1).

    Returns:
        int: Задержка в секундах (`base * 2^(attempts-1)`).

    Notes:
        Базовая задержка берётся из `NOTIFICATION_RETRY_BASE_SECONDS`.

    Examples:
        >>> compute_retry_delay_seconds(1)
        60
    """
    exponent: int = max(0, attempts - 1)
    base: int = max(1, int(settings.notification_retry_base_seconds))

    return int(base) * int(2**exponent)


def record_delivery_failure(event: OutboxEvent) -> None:
    """
    Пишет безопасную запись аудита об исчерпании попыток доставки.

    Args:
        event: Outbox-событие в статусе `failed`.

    Notes:
        Запись содержит тип события, UUID события и число попыток; без
        получателей, email, телефонов и текстов.

    Examples:
        >>> record_delivery_failure(event)
    """
    log_audit(
        AuditEvent.NOTIFICATION_DELIVERY_FAILED,
        actor_type=AuditActorType.SYSTEM,
        entity_type="outbox_event",
        entity_id=event.id,
        details={
            "event_type": event.event_type,
            "event_id": str(event.id),
            "attempts": event.attempts,
        },
    )


async def process_single_outbox_event(
    session: AsyncSession,
    event: OutboxEvent,
    now: datetime,
) -> None:
    """
    Обрабатывает одно outbox-событие: доставка, ретрай или `failed`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event: Обрабатываемое событие.
        now: Текущее время UTC.

    Notes:
        Увеличивает `attempts` при каждой попытке; при ошибке планирует
        повтор с экспоненциальной задержкой; после
        `NOTIFICATION_MAX_ATTEMPTS` переводит в `failed` и пишет аудит.
        В payload сохраняется безопасный список доставок `deliveries`.

    Examples:
        >>> await process_single_outbox_event(session, event, datetime.now(UTC))
    """
    original_payload: dict[str, Any] = dict(event.payload or {})
    event.status = OutboxStatus.PROCESSING.value
    event.attempts = event.attempts + 1
    deliveries: list[dict[str, str]] = []
    failed: bool = False

    try:
        deliveries, failed = await deliver_event_to_recipients(session, event)
    except Exception as error:
        failed = True
        event.last_error = f"processing_failed:{type(error).__name__}"

    event.payload = {**original_payload, DELIVERY_RESULTS_KEY: deliveries}

    if not failed:
        event.status = OutboxStatus.DELIVERED.value
        event.processed_at = now
        event.last_error = None

        return

    if event.last_error is None:
        event.last_error = "delivery_failed"

    max_attempts: int = max(1, settings.notification_max_attempts)

    if event.attempts >= max_attempts:
        event.status = OutboxStatus.FAILED.value
        event.processed_at = now
        record_delivery_failure(event)
    else:
        event.status = OutboxStatus.PENDING.value
        event.processed_at = None
        event.available_at = now + timedelta(seconds=compute_retry_delay_seconds(event.attempts))


async def process_outbox_events(
    session: AsyncSession,
    now: datetime | None = None,
    limit: int = OUTBOX_BATCH_LIMIT,
) -> int:
    """
    Обрабатывает доступные pending-события outbox.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        now: Необязательное текущее время UTC.
        limit: Максимальное число событий за проход.

    Returns:
        int: Количество обработанных событий.

    Notes:
        Выбираются события в статусе `pending` с `available_at <= now`;
        после каждого события изменения фиксируются коммитом.

    Examples:
        >>> processed = await process_outbox_events(session)
    """
    current_time: datetime = now if now is not None else datetime.now(UTC)
    statement: Any = (
        select(OutboxEvent)
        .where(
            OutboxEvent.status == OutboxStatus.PENDING.value,
            OutboxEvent.available_at <= current_time,
        )
        .order_by(OutboxEvent.created_at)
        .limit(limit)
    )
    result: Any = await session.execute(statement)
    events: list[OutboxEvent] = list(result.scalars().all())
    oldest_created_at: datetime | None = min((event.created_at for event in events), default=None)
    lag_seconds: float = (
        max(0.0, (current_time - oldest_created_at).total_seconds()) if oldest_created_at is not None else 0.0
    )
    set_outbox_lag_seconds(lag_seconds)

    for event in events:
        await process_single_outbox_event(session, event, current_time)
        await session.commit()

    return len(events)


async def schedule_lesson_reminders(session: AsyncSession, now: datetime | None = None) -> int:
    """
    Ставит в outbox напоминания о занятиях за `REMINDER_BEFORE_MINUTES`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        now: Необязательное текущее время UTC.

    Returns:
        int: Количество созданных событий `lesson.reminder`.

    Raises:
        Exception: Не выбрасывает явно; ошибки БД пробрасываются.

    Notes:
        Напоминание создаётся для запланированных занятий, до старта которых
        осталось не больше `REMINDER_BEFORE_MINUTES` минут; дубль по занятию
        не создаётся.

    Examples:
        >>> created = await schedule_lesson_reminders(session)
    """

    from app.modules.schedule import Lesson, LessonStatus

    current_time: datetime = now if now is not None else datetime.now(UTC)
    horizon: datetime = current_time + timedelta(minutes=max(0, settings.reminder_before_minutes))
    statement: Any = (
        select(Lesson)
        .where(
            Lesson.status == LessonStatus.PLANNED.value,
            Lesson.starts_at > current_time,
            Lesson.starts_at <= horizon,
        )
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)
    lessons: list[Any] = list(result.scalars().all())
    created: int = 0

    for lesson in lessons:
        exists: bool = await has_outbox_event(
            session,
            event_type=LESSON_REMINDER_EVENT_TYPE,
            payload_key="lesson_id",
            payload_value=str(lesson.id),
        )

        if exists:
            continue

        await add_outbox_event(
            session,
            event_type=LESSON_REMINDER_EVENT_TYPE,
            payload={
                "lesson_id": str(lesson.id),
                "group_id": str(lesson.group_id),
                "starts_at": lesson.starts_at.isoformat(),
            },
        )
        created += 1

    if created:
        await session.commit()

    return created


__all__ = [
    "compute_retry_delay_seconds",
    "deliver_channel",
    "deliver_event_to_recipients",
    "deliver_to_user",
    "load_active_fcm_tokens",
    "process_outbox_events",
    "process_single_outbox_event",
    "record_delivery_failure",
    "run_channel_transport",
    "schedule_lesson_reminders",
]
