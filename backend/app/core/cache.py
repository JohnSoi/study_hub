"""
Кэширование публичного каталога в Redis с версионированием.
"""

import json
from collections.abc import Awaitable
from typing import Any, cast

from .config import settings
from .consts import CATALOG_PUBLIC_KEY_PREFIX, CATALOG_PUBLIC_VERSION_KEY, UTF8_ENCODING
from .metrics import record_cache_request
from .redis import redis_client


async def get_public_cache_version() -> str:
    """
    Возвращает текущую версию публичного каталога из Redis.

    Returns:
        str: Строковое значение версии или `"0"`, если ключ ещё не создан.

    Notes:
        Версия увеличивается при изменении курса, плана, группы, филиала
        или публичного профиля преподавателя.

    Examples:
        >>> version = await get_public_cache_version()
    """
    raw: str | None = await cast(Awaitable[str | None], redis_client.get(CATALOG_PUBLIC_VERSION_KEY))
    return raw if raw is not None else "0"


async def invalidate_public_catalog_cache() -> None:
    """
    Инвалидирует кэш публичного каталога, увеличивая версию.

    Notes:
        Все ключи старой версии перестают использоваться и истекают по TTL.

    Examples:
        >>> await invalidate_public_catalog_cache()
    """
    await cast(Awaitable[Any], redis_client.incr(CATALOG_PUBLIC_VERSION_KEY))


async def build_public_cache_key(name: str) -> str:
    """
    Строит ключ кэша публичного каталога для текущей версии.

    Args:
        name: Логическое имя закэшированного ответа (например, `courses`).

    Returns:
        str: Ключ вида `catalog:public:{version}:{name}`.

    Notes:
        Версия берётся из `catalog:public:version`.

    Examples:
        >>> key = await build_public_cache_key("courses")
    """
    version: str = await get_public_cache_version()
    return f"{CATALOG_PUBLIC_KEY_PREFIX}{version}:{name}"


async def get_public_cache_value(name: str) -> Any | None:
    """
    Читает значение из кэша публичного каталога.

    Args:
        name: Логическое имя закэшированного ответа.

    Returns:
        Any | None: Разобранное JSON-значение или `None` при промахе/повреждении.

    Notes:
        Повреждённое значение игнорируется и считается промахом кэша.

    Examples:
        >>> value = await get_public_cache_value("courses")
    """
    key: str = await build_public_cache_key(name)
    raw: str | None = await cast(Awaitable[str | None], redis_client.get(key))

    if raw is None:
        record_cache_request("catalog", "miss")
        return None

    try:
        parsed: Any = json.loads(raw)
    except ValueError:
        record_cache_request("catalog", "miss")
        return None

    record_cache_request("catalog", "hit")
    return parsed


async def set_public_cache_value(name: str, value: Any) -> None:
    """
    Сохраняет значение в кэш публичного каталога с TTL из настроек.

    Args:
        name: Логическое имя закэшированного ответа.
        value: JSON-сериализуемое значение.

    Notes:
        TTL задаётся `CATALOG_CACHE_TTL_SECONDS`.

    Examples:
        >>> await set_public_cache_value("courses", [])
    """
    key: str = await build_public_cache_key(name)
    encoded: str = json.dumps(value, ensure_ascii=False)
    ttl: int = max(1, settings.catalog_cache_ttl_seconds)
    await cast(
        Awaitable[Any],
        redis_client.set(key, encoded.encode(UTF8_ENCODING), ex=ttl),
    )


__all__ = [
    "build_public_cache_key",
    "get_public_cache_value",
    "get_public_cache_version",
    "invalidate_public_catalog_cache",
    "set_public_cache_value",
]
