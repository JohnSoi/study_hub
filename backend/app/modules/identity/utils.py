"""
Вспомогательные функции модуля identity: ключи Redis, cookie, сериализация сессий.
"""

from datetime import UTC, datetime
from uuid import UUID

from fastapi import Request, Response

from app.core import UnprocessableError, settings

from .consts import (
    MIN_SECONDS_TTL,
    REFRESH_COOKIE_NAME,
    REFRESH_COOKIE_PATH,
    REFRESH_FAMILY_KEY_PATTERN,
    REFRESH_FAMILY_KEY_TEMPLATE,
    REFRESH_JTI_KEY_PATTERN,
    REFRESH_JTI_KEY_TEMPLATE,
    SECONDS_IN_DAY,
)
from .schemas import RefreshSessionRecord


def normalize_email(email: str) -> str:
    """
    Нормализует email для поиска и хранения.

    Args:
        email: Исходный email пользователя.

    Returns:
        str: Email без крайних пробелов в нижнем регистре.

    Notes:
        Уникальность email в БД обеспечивается индексом по `lower(email)`;
        нормализация используется во всех запросах аутентификации.

    Examples:
        >>> normalize_email("  User@Example.COM ")
        'user@example.com'
    """
    return email.strip().lower()


def normalize_full_name(full_name: str) -> str:
    """
    Проверяет и нормализует полное имя пользователя.

    Args:
        full_name: Исходное полное имя.

    Returns:
        str: Имя без крайних пробелов.

    Raises:
        UnprocessableError: Если имя пустое или длиннее 200 символов.

    Notes:
        Проверка нужна для CLI и сервисов, вызываемых без Pydantic-схемы.

    Examples:
        >>> normalize_full_name("  Иван Иванов ")
        'Иван Иванов'
    """
    cleaned: str = full_name.strip()

    if not cleaned or len(cleaned) > 200:
        raise UnprocessableError("Некорректное имя пользователя.", code="invalid_full_name")

    return cleaned


def build_refresh_jti_key(user_id: UUID, jti: str) -> str:
    """
    Строит Redis-ключ записи refresh-токена по пользователю и `jti`.

    Args:
        user_id: UUID пользователя.
        jti: Уникальный идентификатор refresh-токена.

    Returns:
        str: Ключ вида `refresh:{user_id}:{jti}`.

    Notes:
        Формат ключа закреплён в `REFRESH_JTI_KEY_TEMPLATE`.

    Examples:
        >>> build_refresh_jti_key(user_id, "jti-1").startswith(f"refresh:{user_id}:")
        True
    """
    return REFRESH_JTI_KEY_TEMPLATE.format(user_id=user_id, jti=jti)


def build_refresh_family_key(user_id: UUID, family_id: str) -> str:
    """
    Строит Redis-ключ множества `jti` семейства refresh-токенов.

    Args:
        user_id: UUID пользователя.
        family_id: Идентификатор семейства токенов (`fam`).

    Returns:
        str: Ключ вида `refresh:family:{user_id}:{fam}`.

    Notes:
        Множество хранит все выпущенные в семействе `jti` для reuse-детекции.

    Examples:
        >>> build_refresh_family_key(user_id, "fam-1").startswith(f"refresh:family:{user_id}:")
        True
    """
    return REFRESH_FAMILY_KEY_TEMPLATE.format(user_id=user_id, fam=family_id)


def build_user_refresh_pattern(user_id: UUID) -> str:
    """
    Возвращает шаблон SCAN для всех refresh-записей пользователя.

    Args:
        user_id: UUID пользователя.

    Returns:
        str: Шаблон вида `refresh:{user_id}:*`.

    Notes:
        Используется для отзыва всех сессий пользователя без команды `KEYS`.

    Examples:
        >>> build_user_refresh_pattern(user_id)
        'refresh:...:*'
    """
    return REFRESH_JTI_KEY_PATTERN.format(user_id=user_id)


def build_user_family_pattern(user_id: UUID) -> str:
    """
    Возвращает шаблон SCAN для всех семейств refresh-токенов пользователя.

    Args:
        user_id: UUID пользователя.

    Returns:
        str: Шаблон вида `refresh:family:{user_id}:*`.

    Notes:
        Позволяет найти семейства даже при отсутствии части `jti`-записей.

    Examples:
        >>> build_user_family_pattern(user_id)
        'refresh:family:...:*'
    """
    return REFRESH_FAMILY_KEY_PATTERN.format(user_id=user_id)


def refresh_ttl_from_exp(exp_timestamp: int) -> int:
    """
    Вычисляет оставшийся TTL refresh-токена в секундах.

    Args:
        exp_timestamp: Время истечения токена (Unix timestamp, секунды).

    Returns:
        int: Неотрицательное число секунд (минимум 1).

    Notes:
        TTL используется для ключей Redis, чтобы они истекали вместе с токеном.

    Examples:
        >>> refresh_ttl_from_exp(0)
        1
    """
    now_seconds: int = int(datetime.now(UTC).timestamp())
    ttl: int = exp_timestamp - now_seconds

    return max(MIN_SECONDS_TTL, ttl)


def refresh_family_ttl_seconds() -> int:
    """
    Возвращает TTL множества семейства refresh-токенов.

    Returns:
        int: Полный срок жизни refresh-токена в секундах из настроек.

    Notes:
        TTL семейства обновляется при каждой ротации токена.

    Examples:
        >>> refresh_family_ttl_seconds() > 0
        True
    """
    return settings.refresh_token_expire_days * SECONDS_IN_DAY


def encode_refresh_session(record: RefreshSessionRecord) -> str:
    """
    Сериализует запись refresh-сессии в JSON для Redis.

    Args:
        record: Запись сессии с семейством, устройством и статусом.

    Returns:
        str: JSON-строка записи.

    Notes:
        Формат читается только `decode_refresh_session`.

    Examples:
        >>> encode_refresh_session(record).startswith("{")
        True
    """
    return record.model_dump_json()


def decode_refresh_session(value: str) -> RefreshSessionRecord | None:
    """
    Разбирает JSON-запись refresh-сессии из Redis.

    Args:
        value: Строка значения из Redis.

    Returns:
        RefreshSessionRecord | None: Разобранная запись или `None` при повреждённом формате.

    Notes:
        Повреждённое значение считается отсутствующим токеном.

    Examples:
        >>> decode_refresh_session("not-json") is None
        True
    """
    try:
        return RefreshSessionRecord.model_validate_json(value)
    except ValueError:
        return None


def set_refresh_cookie(response: Response, refresh_token: str) -> None:
    """
    Устанавливает httpOnly cookie refresh-токена для web-клиента.

    Args:
        response: Объект ответа FastAPI.
        refresh_token: Подписанный refresh JWT.

    Notes:
        Cookie имеет путь `/api/v1/auth`, `HttpOnly`, `SameSite=Lax`
        и флаг `Secure` в production-окружении.

    Examples:
        >>> set_refresh_cookie(response, token)
    """
    max_age: int = settings.refresh_token_expire_days * SECONDS_IN_DAY
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=max_age,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite="lax",
        secure=settings.environment == "production",
    )


def clear_refresh_cookie(response: Response) -> None:
    """
    Удаляет cookie refresh-токена у web-клиента.

    Args:
        response: Объект ответа FastAPI.

    Notes:
        Путь удаления должен совпадать с путём установки `/api/v1/auth`.

    Examples:
        >>> clear_refresh_cookie(response)
    """
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite="lax",
        secure=settings.environment == "production",
    )


def extract_bearer_token(request: Request) -> str | None:
    """
    Извлекает Bearer-токен из заголовка `Authorization`.

    Args:
        request: Текущий HTTP-запрос FastAPI.

    Returns:
        str | None: Токен без слова `Bearer` или `None`, если заголовка нет
        или формат не Bearer.

    Notes:
        Не выполняет проверку подписи токена — это делает `decode_token`.

    Examples:
        >>> extract_bearer_token(request)
        'eyJ...'
    """
    header: str | None = request.headers.get("Authorization")

    if not header:
        return None

    parts: list[str] = header.split(" ", 1)

    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None

    token: str = parts[1].strip()

    if not token:
        return None

    return token


__all__ = [
    "build_refresh_family_key",
    "build_refresh_jti_key",
    "build_user_family_pattern",
    "build_user_refresh_pattern",
    "clear_refresh_cookie",
    "decode_refresh_session",
    "encode_refresh_session",
    "extract_bearer_token",
    "normalize_email",
    "normalize_full_name",
    "refresh_family_ttl_seconds",
    "refresh_ttl_from_exp",
    "set_refresh_cookie",
]
