"""
Криптографическое ядро: пароли Argon2id, JWT, API-ключи, хэш IP и шифрование полей.
"""

import asyncio
import hashlib
import ipaddress
import secrets
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import jwt
from cryptography.fernet import Fernet, InvalidToken
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pydantic import ValidationError

from .config import settings
from .consts import API_KEY_ALPHABET, DUMMY_PASSWORD, IP_HASH_SEPARATOR, UTF8_ENCODING
from .exceptions import (
    ConfigurationError,
    FieldEncryptionError,
    InvalidIpAddressError,
    InvalidTokenError,
)
from .schemas import ApiKeyMaterial, TokenPayload
from .types import TokenType

_password_hasher: PasswordHash = PasswordHash((Argon2Hasher(),))
_password_executor: ThreadPoolExecutor = ThreadPoolExecutor(
    max_workers=settings.password_hash_max_workers,
    thread_name_prefix="studyhub-password",
)
_dummy_password_hash: str = _password_hasher.hash(DUMMY_PASSWORD)


def hash_password_sync(password: str) -> str:
    """
    Хэширует пароль алгоритмом Argon2id синхронно.

    Args:
        password: Открытый пароль пользователя.

    Returns:
        str: Строка Argon2id-хэша для сохранения в БД.

    Notes:
        Синхронный вариант предназначен для CLI и внутренних вызовов;
        в асинхронном коде используйте `hash_password`.

    Examples:
        >>> hashed = hash_password_sync("correct-horse-battery")
        >>> hashed.startswith("$argon2id$")
        True
    """
    return _password_hasher.hash(password)


def verify_password_sync(password: str, password_hash: str) -> bool:
    """
    Проверяет пароль по Argon2id-хэшу синхронно.

    Args:
        password: Проверяемый открытый пароль.
        password_hash: Ранее сохранённый Argon2id-хэш.

    Returns:
        bool: `True`, если пароль соответствует хэшу.

    Notes:
        Повреждённый или неизвестный формат хэша возвращает `False`,
        не раскрывая причину ошибки.

    Examples:
        >>> verify_password_sync("correct-horse-battery", hashed)
        True
    """
    try:
        return _password_hasher.verify(password, password_hash)
    except Exception:
        return False


async def hash_password(password: str) -> str:
    """
    Хэширует пароль Argon2id в ограниченном пуле потоков.

    Args:
        password: Открытый пароль пользователя.

    Returns:
        str: Строка Argon2id-хэша.

    Notes:
        Не блокирует event loop; число потоков задаётся `PASSWORD_HASH_MAX_WORKERS`.

    Examples:
        >>> hashed = await hash_password("correct-horse-battery")
    """
    loop: asyncio.AbstractEventLoop = asyncio.get_running_loop()
    result: str = await loop.run_in_executor(_password_executor, hash_password_sync, password)

    return result


async def verify_password(password: str, password_hash: str) -> bool:
    """
    Проверяет пароль по Argon2id-хэшу в ограниченном пуле потоков.

    Args:
        password: Проверяемый открытый пароль.
        password_hash: Сохранённый Argon2id-хэш.

    Returns:
        bool: `True`, если пароль соответствует хэшу.

    Notes:
        Не блокирует event loop; повреждённый хэш даёт `False`.

    Examples:
        >>> await verify_password("correct-horse-battery", hashed)
        True
    """
    loop: asyncio.AbstractEventLoop = asyncio.get_running_loop()
    result: bool = await loop.run_in_executor(_password_executor, verify_password_sync, password, password_hash)

    return result


async def verify_dummy_password(password: str) -> bool:
    """
    Выполняет проверку пароля по dummy-хэшу для выравнивания времени ответа.

    Args:
        password: Проверяемый открытый пароль.

    Returns:
        bool: Результат проверки против фиктивного хэша (не используется как решение).

    Notes:
        Применяется для несуществующего email, чтобы не раскрывать его наличие
        по времени ответа.

    Examples:
        >>> await verify_dummy_password("any-password")
        False
    """
    result: bool = await verify_password(password, _dummy_password_hash)

    return result


async def verify_password_or_dummy(password: str, password_hash: str | None) -> bool:
    """
    Проверяет пароль или выполняет dummy-проверку, если пользователь не найден.

    Args:
        password: Проверяемый открытый пароль.
        password_hash: Хэш пароля из БД или `None`, если пользователь не найден.

    Returns:
        bool: `True` только при наличии корректного хэша и совпадения пароля.

    Notes:
        Для отсутствующего хэша возвращает `False`, но тратит сопоставимое время
        на Argon2id-проверку dummy-хэша.

    Examples:
        >>> await verify_password_or_dummy("any-password", None)
        False
    """

    if not password_hash:
        await verify_dummy_password(password)

        return False

    return await verify_password(password, password_hash)


def _build_token(
    user_id: UUID,
    token_type: TokenType,
    expires_delta: timedelta,
    *,
    family_id: str | None = None,
    device_id: str | None = None,
) -> str:
    """Создаёт подписанный JWT с обязательными claims."""
    now: datetime = datetime.now(UTC)
    issued_at: int = int(now.timestamp())
    expires_at: int = int((now + expires_delta).timestamp())
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "type": token_type.value,
        "jti": str(uuid4()),
        "fam": family_id if family_id is not None else str(uuid4()),
        "iat": issued_at,
        "exp": expires_at,
    }

    if device_id is not None:
        payload["did"] = device_id

    token: str = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    return token


def create_access_token(
    user_id: UUID,
    *,
    family_id: str | None = None,
    device_id: str | None = None,
) -> str:
    """
    Создаёт access JWT пользователя.

    Args:
        user_id: UUID пользователя, который будет помещён в claim `sub`.
        family_id: Необязательный идентификатор семейства токенов сессии.
        device_id: Необязательный идентификатор устройства (`did`).

    Returns:
        str: Подписанный access-токен.

    Notes:
        Время жизни задаётся `ACCESS_TOKEN_EXPIRE_MINUTES`; claims включают
        `sub`, `type`, `jti`, `fam`, `iat`, `exp` и опционально `did`.

    Examples:
        >>> token = create_access_token(user_id)
    """
    expires_delta: timedelta = timedelta(minutes=settings.access_token_expire_minutes)

    return _build_token(
        user_id,
        TokenType.ACCESS,
        expires_delta,
        family_id=family_id,
        device_id=device_id,
    )


def create_refresh_token(
    user_id: UUID,
    *,
    family_id: str | None = None,
    device_id: str | None = None,
) -> str:
    """
    Создаёт refresh JWT пользователя.

    Args:
        user_id: UUID пользователя, который будет помещён в claim `sub`.
        family_id: Идентификатор семейства для ротации и reuse-детекции.
        device_id: Идентификатор устройства (`did`) для мобильных клиентов.

    Returns:
        str: Подписанный refresh-токен.

    Notes:
        Время жизни задаётся `REFRESH_TOKEN_EXPIRE_DAYS`. Если `family_id`
        не передан, генерируется новый UUID семейства.

    Examples:
        >>> token = create_refresh_token(user_id, device_id="device-1")
    """
    expires_delta: timedelta = timedelta(days=settings.refresh_token_expire_days)

    return _build_token(
        user_id,
        TokenType.REFRESH,
        expires_delta,
        family_id=family_id,
        device_id=device_id,
    )


def decode_token(token: str, *, expected_type: TokenType | None = None) -> TokenPayload:
    """
    Проверяет подпись, срок действия и структуру JWT.

    Args:
        token: Строка JWT.
        expected_type: Ожидаемый тип токена (`access` или `refresh`).

    Returns:
        TokenPayload: Проверенные claims токена.

    Raises:
        InvalidTokenError: Если токен просрочен, повреждён, не прошёл проверку
            подписи, имеет неверную структуру или неожиданный тип.

    Notes:
        Дополнительные неизвестные claims отклоняются схемой `TokenPayload`.

    Examples:
        >>> payload = decode_token(token, expected_type="access")
        >>> payload.type
        'access'
    """
    try:
        raw_payload: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "type", "jti", "fam", "iat", "exp"]},
        )
        payload: TokenPayload = TokenPayload.model_validate(raw_payload)
    except (jwt.PyJWTError, ValidationError, TypeError):
        raise InvalidTokenError() from None

    if expected_type is not None and payload.type != expected_type:
        raise InvalidTokenError()

    return payload


def generate_api_key() -> str:
    """
    Генерирует новый открытый API-ключ формата `shub_<случайная часть>`.

    Returns:
        str: Открытый API-ключ.

    Notes:
        Префикс и длина случайной части берутся из `Settings`
        (`API_KEY_PREFIX`, `API_KEY_RANDOM_PART_LENGTH`).

    Examples:
        >>> key = generate_api_key()
        >>> key.startswith("shub_")
        True
    """
    random_part: str = "".join(secrets.choice(API_KEY_ALPHABET) for _ in range(settings.api_key_random_part_length))

    return f"{settings.api_key_prefix}{random_part}"


def hash_api_key(plain_key: str) -> str:
    """
    Вычисляет SHA-256-хэш открытого API-ключа.

    Args:
        plain_key: Открытый API-ключ формата `shub_...`.

    Returns:
        str: Hex-строка SHA-256 для хранения в БД.

    Notes:
        В БД никогда не сохраняется открытый ключ.

    Examples:
        >>> len(hash_api_key(generate_api_key()))
        64
    """
    return hashlib.sha256(plain_key.encode(UTF8_ENCODING)).hexdigest()


def hash_token(token: str) -> str:
    """
    Вычисляет SHA-256-хэш произвольного секретного токена.

    Args:
        token: Секретный токен (например, токен iCal-подписки).

    Returns:
        str: Hex-строка SHA-256.

    Notes:
        Используется для хранения токенов только в виде хэша.

    Examples:
        >>> len(hash_token("secret-token"))
        64
    """
    return hashlib.sha256(token.encode(UTF8_ENCODING)).hexdigest()


def extract_api_key_prefix(plain_key: str) -> str:
    """
    Возвращает отображаемый префикс API-ключа для хранения и поиска.

    Args:
        plain_key: Открытый API-ключ.

    Returns:
        str: Первые `API_KEY_DISPLAY_LENGTH` символов ключа.

    Notes:
        Префикс не является секретом в объёме полного ключа и используется
        для идентификации ключа в списке.

    Examples:
        >>> generate_api_key().startswith("shub_")
        True
    """
    display_length: int = min(settings.api_key_display_length, len(plain_key))

    return plain_key[:display_length]


def is_valid_api_key_format(plain_key: str) -> bool:
    """
    Проверяет формат открытого API-ключа без обращения к БД.

    Args:
        plain_key: Проверяемая строка ключа.

    Returns:
        bool: `True`, если ключ имеет ожидаемый префикс, длину и алфавит.

    Notes:
        Проверка формата не подтверждает существование или активность ключа.

    Examples:
        >>> is_valid_api_key_format(generate_api_key())
        True
    """

    if not plain_key.startswith(settings.api_key_prefix):
        return False

    random_part: str = plain_key[len(settings.api_key_prefix) :]

    if len(random_part) != settings.api_key_random_part_length:
        return False

    return all(char in API_KEY_ALPHABET for char in random_part)


def create_api_key_material() -> ApiKeyMaterial:
    """
    Создаёт полный набор данных нового API-ключа.

    Returns:
        ApiKeyMaterial: Открытый ключ, префикс и SHA-256-хэш.

    Notes:
        Открытый ключ возвращается один раз вызывающему коду.

    Examples:
        >>> material = create_api_key_material()
        >>> material.key_hash == hash_api_key(material.plain_key)
        True
    """
    plain_key: str = generate_api_key()
    material: ApiKeyMaterial = ApiKeyMaterial(
        plain_key=plain_key,
        prefix=extract_api_key_prefix(plain_key),
        key_hash=hash_api_key(plain_key),
    )

    return material


def hash_ip(ip_address: str, *, day: date | None = None) -> str:
    """
    Вычисляет солёный суточный SHA-256-хэш IP-адреса.

    Args:
        ip_address: IPv4 или IPv6-адрес в текстовом виде.
        day: Дата (UTC) для ротации соли; по умолчанию текущие сутки UTC.

    Returns:
        str: Hex-строка SHA-256, необратимая без соли.

    Raises:
        InvalidIpAddressError: Если строка не является корректным IP-адресом.

    Notes:
        Сырые IP-адреса не сохраняются в БД, логах и метриках.

    Examples:
        >>> len(hash_ip("203.0.113.10"))
        64
    """
    try:
        normalized: str = ipaddress.ip_address(ip_address.strip()).compressed
    except ValueError:
        raise InvalidIpAddressError() from None

    hash_day: date = day if day is not None else datetime.now(UTC).date()
    raw: str = IP_HASH_SEPARATOR.join((settings.ip_hash_salt, hash_day.isoformat(), normalized))

    return hashlib.sha256(raw.encode(UTF8_ENCODING)).hexdigest()


def _build_fernet(key: str | None = None) -> Fernet:
    """Создаёт Fernet из переданного ключа или `FIELD_ENCRYPTION_KEY`."""
    raw_key: str = key if key is not None else settings.field_encryption_key

    if not raw_key:
        raise ConfigurationError("FIELD_ENCRYPTION_KEY не задан.")

    try:
        return Fernet(raw_key.encode(UTF8_ENCODING))
    except Exception:
        raise ConfigurationError("Некорректный FIELD_ENCRYPTION_KEY.") from None


def encrypt_field(value: str, *, key: str | None = None) -> str:
    """
    Шифрует значение поля с помощью Fernet.

    Args:
        value: Открытое значение для шифрования.
        key: Необязательный Fernet-ключ; по умолчанию `FIELD_ENCRYPTION_KEY`.

    Returns:
        str: Токен шифротекста в URL-safe base64.

    Raises:
        ConfigurationError: Если ключ отсутствует или некорректен.
        FieldEncryptionError: Если значение не удалось зашифровать.

    Notes:
        Используется для телефонных номеров лидов и других персональных полей.

    Examples:
        >>> token = encrypt_field("+79001234567")
        >>> decrypt_field(token)
        '+79001234567'
    """
    fernet: Fernet = _build_fernet(key)

    try:
        token: str = fernet.encrypt(value.encode(UTF8_ENCODING)).decode(UTF8_ENCODING)
    except Exception:
        raise FieldEncryptionError() from None

    return token


def decrypt_field(token: str, *, key: str | None = None) -> str:
    """
    Расшифровывает значение поля, зашифрованное Fernet.

    Args:
        token: Шифротекст, полученный из `encrypt_field`.
        key: Необязательный Fernet-ключ; по умолчанию `FIELD_ENCRYPTION_KEY`.

    Returns:
        str: Открытое значение поля.

    Raises:
        ConfigurationError: Если ключ отсутствует или некорректен.
        FieldEncryptionError: Если шифротекст повреждён или ключ не подходит.

    Notes:
        Сообщение об ошибке не раскрывает ни ключ, ни расшифрованное значение.

    Examples:
        >>> decrypt_field(token)
        '+79001234567'
    """
    fernet: Fernet = _build_fernet(key)

    try:
        plain: str = fernet.decrypt(token.encode(UTF8_ENCODING)).decode(UTF8_ENCODING)
    except (InvalidToken, ValueError, UnicodeDecodeError):
        raise FieldEncryptionError() from None

    return plain


def generate_field_encryption_key() -> str:
    """
    Генерирует новый Fernet-ключ для `FIELD_ENCRYPTION_KEY`.

    Returns:
        str: URL-safe base64-ключ длиной 44 символа.

    Notes:
        Ключ следует сохранить в секретах окружения и не коммитить в репозиторий.

    Examples:
        >>> len(generate_field_encryption_key())
        44
    """
    key: str = Fernet.generate_key().decode(UTF8_ENCODING)

    return key
