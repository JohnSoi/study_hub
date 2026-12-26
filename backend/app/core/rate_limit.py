"""
Атомарный rate limiting на Redis с заголовками лимита и ответом `429`.
"""

from collections.abc import Awaitable
from typing import cast

from fastapi import Request, Response

from .config import settings
from .consts import IP_HASH_SEPARATOR, RATE_LIMIT_KEY_PREFIXES, RATE_LIMIT_LUA_SCRIPT
from .exceptions import ConfigurationError, InvalidIpAddressError, RateLimitError
from .metrics import record_rate_limit_exceeded
from .redis import redis_client
from .schemas import RateLimitResult
from .security import hash_ip, hash_token
from .types import RateLimitScope


def build_rate_limit_key(scope: RateLimitScope, identifier: str) -> str:
    """
    Собирает полный Redis-ключ лимита из префикса сценария и идентификатора.

    Args:
        scope: Сценарий rate limiting.
        identifier: Идентификатор субъекта (хэш IP, UUID пользователя или ключа).

    Returns:
        str: Ключ вида `rl:<scope>:<identifier>`.

    Notes:
        Префиксы задаются в `RATE_LIMIT_KEY_PREFIXES`, чтобы ключи были
        согласованы между модулями.

    Examples:
        >>> build_rate_limit_key(RateLimitScope.AUTH, "abc")
        'rl:auth:abc'
    """
    prefix: str = RATE_LIMIT_KEY_PREFIXES[scope]

    return f"{prefix}{identifier}"


async def hit_rate_limit(
    scope: RateLimitScope,
    identifier: str,
    *,
    limit: int,
    window_seconds: int,
) -> RateLimitResult:
    """
    Увеличивает счётчик запросов и возвращает состояние лимита.

    Args:
        scope: Сценарий rate limiting.
        identifier: Идентификатор субъекта (хэш IP, UUID пользователя или ключа).
        limit: Максимальное число запросов в окне.
        window_seconds: Длительность окна в секундах.

    Returns:
        RateLimitResult: Признак разрешения, остаток, время сброса и `Retry-After`.

    Raises:
        ConfigurationError: Если лимит или окно не положительны.

    Notes:
        Выполняет атомарный Lua-скрипт `INCR` + `EXPIRE` + `TIME` на Redis,
        поэтому параллельные запросы не превышают лимит из-за гонок.

    Examples:
        >>> result = await hit_rate_limit(RateLimitScope.AUTH, "abc", limit=10, window_seconds=60)
        >>> result.allowed
        True
    """

    if limit <= 0 or window_seconds <= 0:
        raise ConfigurationError("Параметры rate limit должны быть положительными.")

    key: str = build_rate_limit_key(scope, identifier)
    raw_result: list[int] = await cast(
        Awaitable[list[int]],
        redis_client.eval(RATE_LIMIT_LUA_SCRIPT, 1, key, window_seconds),
    )
    current: int = int(raw_result[0])
    ttl: int = int(raw_result[1])
    reset_at: int = int(raw_result[2])
    allowed: bool = current <= limit
    remaining: int = max(0, limit - current)
    retry_after: int | None = max(1, ttl) if not allowed else None
    result: RateLimitResult = RateLimitResult(
        allowed=allowed,
        limit=limit,
        remaining=remaining,
        reset=reset_at,
        retry_after=retry_after,
    )

    return result


def get_request_identifier(request: Request) -> str:
    """
    Возвращает приватный идентификатор клиента для ключа rate limit.

    Args:
        request: Текущий HTTP-запрос FastAPI.

    Returns:
        str: Суточный солёный хэш IP-адреса клиента (или запасной SHA-256-хэш
        для нестандартных значений `client.host`, например в тестах).

    Notes:
        Сырой IP-адрес не попадает в Redis-ключи и логи; для валидных IP
        используется `hash_ip`, для прочих хостов — `hash_token` с солью.

    Examples:
        >>> identifier = get_request_identifier(request)
        >>> len(identifier)
        64
    """
    host: str = request.client.host if request.client is not None else "unknown"

    try:
        return hash_ip(host)
    except InvalidIpAddressError:
        fallback_value: str = f"{settings.ip_hash_salt}{IP_HASH_SEPARATOR}{host}"
        return hash_token(fallback_value)


async def enforce_rate_limit(
    request: Request,
    response: Response,
    scope: RateLimitScope,
    identifier: str,
    *,
    limit: int,
    window_seconds: int,
) -> RateLimitResult:
    """
    Проверяет лимит, добавляет заголовки в ответ и выбрасывает `429` при отказе.

    Args:
        request: Текущий HTTP-запрос FastAPI (для сохранения заголовков в `state`).
        response: Объект ответа FastAPI для установки заголовков `X-RateLimit-*`.
        scope: Сценарий rate limiting.
        identifier: Идентификатор субъекта (хэш IP, UUID пользователя или ключа).
        limit: Максимальное число запросов в окне.
        window_seconds: Длительность окна в секундах.

    Returns:
        RateLimitResult: Результат проверки лимита для успешного запроса.

    Raises:
        RateLimitError: Если лимит превышен; содержит заголовки лимита и `Retry-After`.

    Notes:
        Заголовки также сохраняются в `request.state.rate_limit_headers`, чтобы
        обработчики ошибок (`401`, `422` и др.) добавили их в итоговый ответ.

    Examples:
        >>> await enforce_rate_limit(request, response, RateLimitScope.AUTH, "abc", limit=10, window_seconds=60)
    """
    result: RateLimitResult = await hit_rate_limit(
        scope,
        identifier,
        limit=limit,
        window_seconds=window_seconds,
    )
    headers: dict[str, str] = result.build_headers()
    response.headers.update(headers)
    request.state.rate_limit_headers = headers

    if not result.allowed:
        record_rate_limit_exceeded(scope.value)
        raise RateLimitError(
            details={"retry_after": result.retry_after},
            headers=headers,
        )

    return result
