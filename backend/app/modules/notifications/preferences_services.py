"""
Сервисы предпочтений доставки уведомлений модуля notifications.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import UnprocessableError
from app.modules.identity import User

from .consts import KNOWN_EVENT_TYPE_SET, MANDATORY_EVENT_TYPES
from .models import NotificationPreference
from .schemas import (
    NotificationPreferenceItem,
    NotificationPreferenceResponse,
    NotificationPreferencesUpdateRequest,
)


def ensure_event_type_known(event_type: str) -> None:
    """
    Проверяет, что тип события входит в известный перечень уведомлений.

    Args:
        event_type: Тип доменного события.

    Raises:
        UnprocessableError: Если тип события неизвестен (`invalid_event_type`).

    Notes:
        Неизвестные события не позволяют настраивать предпочтения.

    Examples:
        >>> ensure_event_type_known("lesson.reminder")
    """

    if event_type not in KNOWN_EVENT_TYPE_SET:
        raise UnprocessableError("Неизвестный тип уведомления.", code="invalid_event_type")


def ensure_preference_allowed(event_type: str, enabled: bool) -> None:
    """
    Запрещает отключение обязательных уведомлений.

    Args:
        event_type: Тип доменного события.
        enabled: Запрашиваемое состояние канала.

    Raises:
        UnprocessableError: Если пытаются отключить обязательное уведомление
            (`mandatory_notification`).

    Notes:
        Обязательные события (счета, отмены занятий, безопасность) всегда
        доставляются независимо от предпочтений.

    Examples:
        >>> ensure_preference_allowed("lesson.rescheduled", False)
    """

    if event_type in MANDATORY_EVENT_TYPES and not enabled:
        raise UnprocessableError(
            "Обязательные уведомления нельзя отключить.",
            code="mandatory_notification",
        )


def build_preference_response(preference: NotificationPreference) -> NotificationPreferenceResponse:
    """
    Собирает DTO предпочтения уведомлений.

    Args:
        preference: ORM-модель предпочтения.

    Returns:
        NotificationPreferenceResponse: DTO предпочтения.

    Notes:
        Используется списком и ответом обновления предпочтений.

    Examples:
        >>> response = build_preference_response(preference)
    """

    from .types import NotificationChannel

    return NotificationPreferenceResponse(
        event_type=preference.event_type,
        channel=NotificationChannel(preference.channel),
        enabled=preference.enabled,
    )


async def list_user_preferences(session: AsyncSession, user_id: UUID) -> list[NotificationPreferenceResponse]:
    """
    Возвращает сохранённые предпочтения пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.

    Returns:
        list[NotificationPreferenceResponse]: Сохранённые предпочтения.

    Notes:
        Отсутствующие записи означают включённый канал по умолчанию.

    Examples:
        >>> preferences = await list_user_preferences(session, user.id)
    """
    statement: Any = (
        select(NotificationPreference)
        .where(NotificationPreference.user_id == user_id)
        .order_by(NotificationPreference.event_type, NotificationPreference.channel)
    )
    result: Any = await session.execute(statement)

    return [build_preference_response(item) for item in result.scalars().all()]


async def apply_preference_item(
    session: AsyncSession,
    user_id: UUID,
    item: NotificationPreferenceItem,
) -> None:
    """
    Применяет одно изменение предпочтения к БД без коммита.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.
        item: Изменяемое предпочтение.

    Raises:
        UnprocessableError: Если тип события неизвестен или отключается
            обязательное уведомление.

    Notes:
        Создаёт запись при отсутствии или обновляет существующую.

    Examples:
        >>> await apply_preference_item(session, user.id, item)
    """
    ensure_event_type_known(item.event_type)
    ensure_preference_allowed(item.event_type, item.enabled)
    statement: Any = select(NotificationPreference).where(
        NotificationPreference.user_id == user_id,
        NotificationPreference.event_type == item.event_type,
        NotificationPreference.channel == item.channel.value,
    )
    result: Any = await session.execute(statement)
    preference: NotificationPreference | None = result.scalar_one_or_none()

    if preference is None:
        preference = NotificationPreference(
            user_id=user_id,
            event_type=item.event_type,
            channel=item.channel.value,
            enabled=item.enabled,
        )
        session.add(preference)
    else:
        preference.enabled = item.enabled

    await session.flush()


async def update_user_preferences(
    session: AsyncSession,
    actor: User,
    payload: NotificationPreferencesUpdateRequest,
) -> list[NotificationPreferenceResponse]:
    """
    Обновляет предпочтения доставки уведомлений пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        payload: Список изменений или одиночное предпочтение.

    Returns:
        list[NotificationPreferenceResponse]: Все сохранённые предпочтения
        пользователя после обновления.

    Raises:
        UnprocessableError: Если тип события неизвестен или отключается
            обязательное уведомление (`mandatory_notification`).

    Notes:
        Обновление атомарно: при ошибке валидации изменения не сохраняются.

    Examples:
        >>> preferences = await update_user_preferences(session, user, payload)
    """
    items: list[NotificationPreferenceItem] = payload.normalized_items()

    for item in items:
        await apply_preference_item(session, actor.id, item)

    await session.commit()

    return await list_user_preferences(session, actor.id)


def is_channel_enabled_for_event(
    preferences: dict[tuple[UUID, str, str], bool],
    user_id: UUID,
    event_type: str,
    channel: str,
) -> bool:
    """
    Проверяет доступность канала для события с учётом предпочтений.

    Args:
        preferences: Карта предпочтений `(user_id, event_type, channel) -> enabled`.
        user_id: UUID получателя.
        event_type: Тип события.
        channel: Строковое значение канала.

    Returns:
        bool: `True`, если канал разрешён (по умолчанию включён; обязательные
        события всегда включены).

    Notes:
        Используется воркером доставки.

    Examples:
        >>> allowed = is_channel_enabled_for_event(preferences, user_id, "lesson.reminder", "push")
    """

    if event_type in MANDATORY_EVENT_TYPES:
        return True

    return preferences.get((user_id, event_type, channel), True)


async def load_preferences_map(
    session: AsyncSession,
    user_ids: set[UUID],
    event_type: str,
) -> dict[tuple[UUID, str, str], bool]:
    """
    Загружает предпочтения получателей для одного типа события.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_ids: Множество UUID получателей.
        event_type: Тип доменного события.

    Returns:
        dict[tuple[UUID, str, str], bool]: Карта предпочтений.

    Notes:
        Отсутствующие тройки трактуются как включённые.

    Examples:
        >>> prefs = await load_preferences_map(session, user_ids, "lesson.reminder")
    """

    if not user_ids:
        return {}

    statement: Any = select(NotificationPreference).where(
        NotificationPreference.user_id.in_(user_ids),
        NotificationPreference.event_type == event_type,
    )
    result: Any = await session.execute(statement)
    preferences: dict[tuple[UUID, str, str], bool] = {}

    for item in result.scalars().all():
        preferences[(item.user_id, item.event_type, item.channel)] = bool(item.enabled)

    return preferences


__all__ = [
    "apply_preference_item",
    "build_preference_response",
    "ensure_event_type_known",
    "ensure_preference_allowed",
    "is_channel_enabled_for_event",
    "list_user_preferences",
    "load_preferences_map",
    "update_user_preferences",
]
