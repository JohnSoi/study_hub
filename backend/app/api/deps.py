"""
Зависимости HTTP API StudyHub: JWT, роли и rate limiting.
"""

from collections.abc import Awaitable, Callable

from fastapi import Depends, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuthenticationError,
    ForbiddenError,
    InvalidTokenError,
    RateLimitScope,
    TokenPayload,
    TokenType,
    UserRole,
    decode_token,
    enforce_rate_limit,
    get_db_session,
    get_request_identifier,
    settings,
)
from app.modules.identity import User, get_user_by_id

bearer_scheme: HTTPBearer = HTTPBearer(auto_error=False)


async def get_current_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> TokenPayload:
    """
    Извлекает и проверяет access JWT из заголовка `Authorization`.

    Args:
        credentials: Учётные данные Bearer из FastAPI `HTTPBearer`.

    Returns:
        TokenPayload: Проверенные claims access-токена.

    Raises:
        AuthenticationError: Если заголовок отсутствует или не Bearer.
        InvalidTokenError: Если токен недействителен, просрочен или не является access.

    Notes:
        Access-токен должен передаваться как `Authorization: Bearer <jwt>`.

    Examples:
        >>> token = await get_current_token(credentials)
    """

    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise AuthenticationError()

    payload: TokenPayload = decode_token(credentials.credentials, expected_type=TokenType.ACCESS)

    return payload


async def get_current_user(
    token: TokenPayload = Depends(get_current_token),
    session: AsyncSession = Depends(get_db_session),
) -> User:
    """
    Возвращает активного пользователя по проверенному access-токену.

    Args:
        token: Проверенные claims access-токена.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        User: Активный пользователь из БД.

    Raises:
        InvalidTokenError: Если пользователь не найден или деактивирован.

    Notes:
        Используется для эндпоинтов, требующих только аутентификации
        без проверки конкретной роли.

    Examples:
        >>> user = await get_current_user(token, session)
    """
    user: User | None = await get_user_by_id(session, token.sub)

    if user is None or not user.is_active:
        raise InvalidTokenError()

    return user


def require_auth(
    scope: str,
    *,
    roles: frozenset[UserRole] | None = None,
) -> Callable[..., Awaitable[User]]:
    """
    Создаёт зависимость аутентификации с проверкой роли для доменного эндпоинта.

    Args:
        scope: Требуемый scope (зарезервирован для проверки API-ключей;
            для JWT используется проверка роли).
        roles: Необязательное множество допустимых ролей; если задано,
            чужая роль даёт `403`.

    Returns:
        Callable[..., Awaitable[User]]: FastAPI-зависимость, возвращающая пользователя.

    Raises:
        ForbiddenError: Если роль пользователя не входит в `roles`.

    Notes:
        Сначала проверяется access JWT и активность пользователя, затем роль.
        Внедрение проверки API-ключей по `scope` добавляется на этапе API-ключей.

    Examples:
        >>> current = Depends(require_auth("courses:read", roles=frozenset({UserRole.ADMIN})))
    """
    allowed_roles: frozenset[str] | None = frozenset(role.value for role in roles) if roles is not None else None

    async def dependency(user: User = Depends(get_current_user)) -> User:
        """Проверяет допустимость роли аутентифицированного пользователя."""

        if allowed_roles is not None and user.role not in allowed_roles:
            raise ForbiddenError()

        return user

    return dependency


async def auth_rate_limit(request: Request, response: Response) -> None:
    """
    Применяет лимит `rl:auth:{ip_hash}` к эндпоинтам аутентификации.

    Args:
        request: Текущий HTTP-запрос FastAPI.
        response: Объект ответа для добавления заголовков `X-RateLimit-*`.

    Raises:
        RateLimitError: Если лимит превышен (`429` с `Retry-After`).

    Notes:
        Лимит и окно берутся из `Settings` (`AUTH_RATE_LIMIT`,
        `AUTH_RATE_WINDOW_SECONDS`). Идентификатор клиента — солёный хэш IP.

    Examples:
        >>> # Использовать как Depends(auth_rate_limit) у эндпоинтов /auth/*
    """
    identifier: str = get_request_identifier(request)
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.AUTH,
        identifier,
        limit=settings.auth_rate_limit,
        window_seconds=settings.auth_rate_window_seconds,
    )


async def public_rate_limit(request: Request, response: Response) -> None:
    """
    Применяет лимит `rl:public:{ip_hash}` к публичным эндпоинтам каталога.

    Args:
        request: Текущий HTTP-запрос FastAPI.
        response: Объект ответа для заголовков `X-RateLimit-*`.

    Raises:
        RateLimitError: Если лимит превышен (`429` с `Retry-After`).

    Notes:
        Лимит и окно берутся из `PUBLIC_RATE_LIMIT` и `PUBLIC_RATE_WINDOW_SECONDS`.

    Examples:
        >>> # Использовать как Depends(public_rate_limit) у эндпоинтов /public/*
    """
    identifier: str = get_request_identifier(request)
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.PUBLIC,
        identifier,
        limit=settings.public_rate_limit,
        window_seconds=settings.public_rate_window_seconds,
    )


async def lead_rate_limit(request: Request, response: Response) -> None:
    """
    Применяет лимит `rl:lead:{ip_hash}` к публичной форме заявки.

    Args:
        request: Текущий HTTP-запрос FastAPI.
        response: Объект ответа для заголовков `X-RateLimit-*`.

    Raises:
        RateLimitError: Если лимит превышен (`429` с `Retry-After`).

    Notes:
        Лимит и окно берутся из `LEAD_RATE_LIMIT` и `LEAD_RATE_WINDOW_SECONDS`.

    Examples:
        >>> # Использовать как Depends(lead_rate_limit) у POST /public/leads
    """
    identifier: str = get_request_identifier(request)
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.LEAD,
        identifier,
        limit=settings.lead_rate_limit,
        window_seconds=settings.lead_rate_window_seconds,
    )


__all__ = [
    "auth_rate_limit",
    "bearer_scheme",
    "get_current_token",
    "get_current_user",
    "lead_rate_limit",
    "public_rate_limit",
    "require_auth",
]
