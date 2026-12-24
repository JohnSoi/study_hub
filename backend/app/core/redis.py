"""
Асинхронное подключение к Redis.
"""

from collections.abc import Awaitable
from typing import cast

from redis.asyncio import Redis

from .config import settings

redis_client: Redis = Redis.from_url(
    settings.redis_url,
    decode_responses=True,
)


async def check_redis() -> bool:
    """
    Проверяет доступность Redis командой `PING`.

    Returns:
        bool: `True`, если Redis ответил на проверку.

    Notes:
        Ошибки соединения не пробрасываются наружу для независимой
        диагностики в health-эндпоинте.

    Examples:
        >>> await check_redis()
        True
    """
    try:
        pong: bool = await cast(Awaitable[bool], redis_client.ping())

    except Exception:
        return False

    return pong


async def close_redis() -> None:
    """
    Закрывает пул соединений Redis при остановке приложения.

    Notes:
        Вызывается в lifespan FastAPI.

    Examples:
        >>> await close_redis()
    """
    await redis_client.aclose()
