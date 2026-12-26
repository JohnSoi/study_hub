"""
Сервисы привязки Telegram-аккаунта модуля notifications.
"""

import secrets
from collections.abc import Awaitable
from datetime import UTC, datetime, timedelta
from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    NotFoundError,
    redis_client,
    settings,
)
from app.modules.identity import User, get_user_by_id

from .consts import (
    TELEGRAM_DEEP_LINK_TEMPLATE,
    TELEGRAM_LINK_CODE_ALPHABET,
    TELEGRAM_LINK_CODE_BYTES,
    TELEGRAM_LINK_CODE_KEY_PREFIX,
)
from .models import TelegramLink
from .schemas import TelegramLinkCodeResponse


def build_telegram_link_key(code: str) -> str:
    """
    Строит Redis-ключ одноразового кода привязки Telegram.

    Args:
        code: Одноразовый код.

    Returns:
        str: Ключ вида `telegram:link:{code}`.

    Notes:
        Код удаляется после успешной привязки; TTL ограничивает срок жизни.

    Examples:
        >>> build_telegram_link_key("ABCDEF")
        'telegram:link:ABCDEF'
    """

    return f"{TELEGRAM_LINK_CODE_KEY_PREFIX}{code}"


def generate_telegram_link_code() -> str:
    """
    Генерирует одноразовый код привязки Telegram.

    Returns:
        str: Код из символов алфавита без неоднозначных символов.

    Notes:
        Длина кода задаётся `TELEGRAM_LINK_CODE_BYTES`; используется
        криптографически стойкий `secrets.choice`.

    Examples:
        >>> len(generate_telegram_link_code())
        6
    """

    return "".join(secrets.choice(TELEGRAM_LINK_CODE_ALPHABET) for _ in range(TELEGRAM_LINK_CODE_BYTES))


async def issue_telegram_link_code(
    session: AsyncSession,
    actor: User,
) -> TelegramLinkCodeResponse:
    """
    Выдаёт одноразовый код привязки Telegram для пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Returns:
        TelegramLinkCodeResponse: Код, срок жизни, имя бота и deep-link.

    Notes:
        Код хранится в Redis с TTL `TELEGRAM_LINK_CODE_TTL_SECONDS` и
        привязан к UUID пользователя.

    Examples:
        >>> response = await issue_telegram_link_code(session, actor)
    """
    _ = session
    code: str = generate_telegram_link_code()
    ttl: int = max(1, settings.telegram_link_code_ttl_seconds)
    expires_at: datetime = datetime.now(UTC) + timedelta(seconds=ttl)
    await cast(
        Awaitable[Any],
        redis_client.set(build_telegram_link_key(code), str(actor.id), ex=ttl),
    )
    username: str | None = settings.telegram_bot_username.strip() or None
    deep_link: str | None = (
        TELEGRAM_DEEP_LINK_TEMPLATE.format(username=username, code=code) if username is not None else None
    )

    return TelegramLinkCodeResponse(
        code=code,
        expires_at=expires_at,
        bot_username=username,
        deep_link=deep_link,
    )


async def get_linked_chat_for_other_user(session: AsyncSession, chat_id: str, user_id: UUID) -> TelegramLink | None:
    """
    Ищет активную привязку чата Telegram к другому пользователю.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        chat_id: Идентификатор чата Telegram.
        user_id: UUID текущего владельца кода.

    Returns:
        TelegramLink | None: Чужая активная привязка чата или `None`.

    Notes:
        Защищает уникальность активного чата между пользователями.

    Examples:
        >>> conflict = await get_linked_chat_for_other_user(session, "123", user.id)
    """
    statement: Any = select(TelegramLink).where(
        TelegramLink.chat_id == chat_id,
        TelegramLink.unlinked_at.is_(None),
    )
    result: Any = await session.execute(statement)
    link: TelegramLink | None = result.scalar_one_or_none()

    if link is None or link.user_id == user_id:
        return None

    return link


async def get_active_user_telegram_link(session: AsyncSession, user_id: UUID) -> TelegramLink | None:
    """
    Возвращает активную привязку Telegram пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.

    Returns:
        TelegramLink | None: Активная привязка или `None`.

    Notes:
        Отвязанные записи (`unlinked_at IS NOT NULL`) не учитываются.

    Examples:
        >>> link = await get_active_user_telegram_link(session, user.id)
    """
    statement: Any = select(TelegramLink).where(
        TelegramLink.user_id == user_id,
        TelegramLink.unlinked_at.is_(None),
    )
    result: Any = await session.execute(statement)
    link: TelegramLink | None = result.scalar_one_or_none()

    return link


async def confirm_telegram_link(
    session: AsyncSession,
    code: str,
    chat_id: str,
) -> TelegramLink:
    """
    Завершает привязку Telegram-чата по одноразовому коду.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        code: Одноразовый код из кабинета пользователя.
        chat_id: Идентификатор чата Telegram.

    Returns:
        TelegramLink: Активная привязка пользователя к чату.

    Raises:
        NotFoundError: Если код неизвестен/истёк или пользователь неактивен.
        ConflictError: Если чат уже привязан к другому активному пользователю
            (`telegram_chat_linked`).

    Notes:
        Код одноразовый: удаляется из Redis после успешной привязки; повторная
        привязка того же пользователя обновляет чат.

    Examples:
        >>> link = await confirm_telegram_link(session, code, "123456789")
    """
    normalized: str = code.strip().upper()
    key: str = build_telegram_link_key(normalized)
    raw_user_id: str | None = await cast(Awaitable[str | None], redis_client.get(key))

    if raw_user_id is None:
        raise NotFoundError()

    try:
        user_id: UUID = UUID(raw_user_id)
    except ValueError:
        await cast(Awaitable[Any], redis_client.delete(key))
        raise NotFoundError() from None

    user: User | None = await get_user_by_id(session, user_id)

    if user is None or not user.is_active:
        await cast(Awaitable[Any], redis_client.delete(key))
        raise NotFoundError()

    conflict: TelegramLink | None = await get_linked_chat_for_other_user(session, chat_id, user.id)

    if conflict is not None:
        raise ConflictError("Чат Telegram уже привязан к другому пользователю.", code="telegram_chat_linked")

    now: datetime = datetime.now(UTC)
    link: TelegramLink | None = await get_active_user_telegram_link(session, user.id)

    if link is None:
        link = TelegramLink(user_id=user.id, chat_id=chat_id, linked_at=now)
        session.add(link)
    else:
        link.chat_id = chat_id
        link.linked_at = now

    await session.commit()
    await session.refresh(link)
    await cast(Awaitable[Any], redis_client.delete(key))

    return link


async def unlink_telegram_account(session: AsyncSession, actor: User) -> None:
    """
    Отвязывает Telegram-аккаунт пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Notes:
        Все активные привязки пользователя получают `unlinked_at`; повторный
        вызов идемпотентен.

    Examples:
        >>> await unlink_telegram_account(session, actor)
    """
    statement: Any = select(TelegramLink).where(
        TelegramLink.user_id == actor.id,
        TelegramLink.unlinked_at.is_(None),
    )
    result: Any = await session.execute(statement)
    now: datetime = datetime.now(UTC)

    for link in result.scalars().all():
        link.unlinked_at = now

    await session.commit()


async def load_active_telegram_chats(
    session: AsyncSession,
    user_ids: set[UUID],
) -> dict[UUID, str]:
    """
    Загружает активные чаты Telegram для набора пользователей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_ids: Множество UUID пользователей.

    Returns:
        dict[UUID, str]: Карта `user_id -> chat_id` активных привязок.

    Notes:
        Используется воркером доставки для эффективной отправки.

    Examples:
        >>> chats = await load_active_telegram_chats(session, user_ids)
    """

    if not user_ids:
        return {}

    statement: Any = select(TelegramLink).where(
        TelegramLink.user_id.in_(user_ids),
        TelegramLink.unlinked_at.is_(None),
    )
    result: Any = await session.execute(statement)

    return {link.user_id: link.chat_id for link in result.scalars().all()}


__all__ = [
    "build_telegram_link_key",
    "confirm_telegram_link",
    "generate_telegram_link_code",
    "get_active_user_telegram_link",
    "get_linked_chat_for_other_user",
    "issue_telegram_link_code",
    "load_active_telegram_chats",
    "unlink_telegram_account",
]
