"""
HTTP-эндпоинты модуля notifications: лента, предпочтения и привязка Telegram.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import get_current_user
from app.core import get_db_session
from app.modules.identity import User

from .feed_services import list_user_notifications
from .preferences_services import list_user_preferences, update_user_preferences
from .schemas import (
    NotificationPreferenceResponse,
    NotificationPreferencesUpdateRequest,
    NotificationResponse,
    TelegramLinkCodeResponse,
)
from .telegram_services import issue_telegram_link_code, unlink_telegram_account

router: APIRouter = APIRouter(tags=["notifications"])


@router.get(
    "/notifications",
    response_model=list[NotificationResponse],
    summary="Лента уведомлений",
)
async def get_notifications(
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[NotificationResponse]:
    """
    Возвращает последние доставленные уведомления пользователя.

    Args:
        limit: Максимальное число записей ленты.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[NotificationResponse]: Локализованные уведомления от новых к старым.

    Notes:
        В ленту попадают только обработанные события, по которым пользователю
        было отправлено хотя бы одно уведомление; в ответе только его каналы.

    Examples:
        >>> response = client.get("/api/v1/notifications", headers=headers)
    """
    return await list_user_notifications(session, current_user, limit=limit)


@router.patch(
    "/notifications/preferences",
    response_model=list[NotificationPreferenceResponse],
    summary="Предпочтения уведомлений",
)
async def patch_notification_preferences(
    payload: NotificationPreferencesUpdateRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[NotificationPreferenceResponse]:
    """
    Обновляет предпочтения доставки уведомлений пользователя.

    Args:
        payload: Список изменений или одиночное предпочтение.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[NotificationPreferenceResponse]: Сохранённые предпочтения пользователя.

    Raises:
        UnprocessableError: Если тип события неизвестен (`invalid_event_type`)
            или отключается обязательное уведомление (`mandatory_notification`).

    Notes:
        Обязательные уведомления (счета, отмены занятий, безопасность) отключить
        нельзя; отсутствующие записи означают включённый канал.

    Examples:
        >>> response = client.patch(
        ...     "/api/v1/notifications/preferences",
        ...     json={"items": [{"event_type": "lesson.rescheduled", "channel": "push", "enabled": False}]},
        ...     headers=headers,
        ... )
    """
    return await update_user_preferences(session, current_user, payload)


@router.get(
    "/notifications/preferences",
    response_model=list[NotificationPreferenceResponse],
    summary="Сохранённые предпочтения",
)
async def get_notification_preferences(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[NotificationPreferenceResponse]:
    """
    Возвращает сохранённые предпочтения уведомлений пользователя.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[NotificationPreferenceResponse]: Сохранённые предпочтения.

    Notes:
        Отсутствующие в списке каналы включены по умолчанию.

    Examples:
        >>> response = client.get("/api/v1/notifications/preferences", headers=headers)
    """
    return await list_user_preferences(session, current_user.id)


@router.post(
    "/telegram/link-code",
    response_model=TelegramLinkCodeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Код привязки Telegram",
)
async def post_telegram_link_code(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> TelegramLinkCodeResponse:
    """
    Выдаёт одноразовый код привязки Telegram-аккаунта.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TelegramLinkCodeResponse: Код, срок жизни, имя бота и deep-link.

    Notes:
        Код хранится в Redis с TTL `TELEGRAM_LINK_CODE_TTL_SECONDS` и удаляется
        после успешной привязки.

    Examples:
        >>> response = client.post("/api/v1/telegram/link-code", headers=headers)
    """
    return await issue_telegram_link_code(session, current_user)


@router.delete(
    "/telegram/link",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отвязка Telegram",
)
async def delete_telegram_link(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Отвязывает Telegram-аккаунт пользователя.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Notes:
        Идемпотентно: если активной привязки нет, возвращается `204`.

    Examples:
        >>> response = client.delete("/api/v1/telegram/link", headers=headers)
    """
    await unlink_telegram_account(session, current_user)


__all__ = ["router"]
