"""
Схемы данных ядра приложения StudyHub.
"""

from uuid import UUID

from pydantic import BaseModel, ConfigDict

from .consts import (
    RATE_LIMIT_HEADER_LIMIT,
    RATE_LIMIT_HEADER_REMAINING,
    RATE_LIMIT_HEADER_RESET,
    RETRY_AFTER_HEADER,
)
from .types import TokenType


class TokenPayload(BaseModel):
    """
    Разобранные claims JWT access- или refresh-токена.

    Attributes:
        sub: UUID пользователя-владельца токена.
        type: Тип токена (access или refresh).
        jti: Уникальный идентификатор токена для ротации и отзыва.
        fam: Идентификатор семейства токенов сессии.
        iat: Время выпуска токена (Unix timestamp, UTC).
        exp: Время истечения токена (Unix timestamp, UTC).
        did: Необязательный идентификатор устройства (`did`).

    Notes:
        `did` присутствует у токенов мобильных устройств; `fam` связывает
        токены одного семейства для reuse-детекции refresh-токенов.

    Examples:
        >>> payload.type
        'access'
    """

    model_config = ConfigDict(extra="forbid")

    sub: UUID
    type: TokenType
    jti: str
    fam: str
    iat: int
    exp: int
    did: str | None = None


class ApiKeyMaterial(BaseModel):
    """
    Сгенерированные данные API-ключа: открытый ключ, префикс и хэш.

    Attributes:
        plain_key: Открытый API-ключ формата `shub_<32 urlsafe>`.
        prefix: Отображаемый префикс ключа для списка и поиска.
        key_hash: SHA-256-хэш открытого ключа для хранения в БД.

    Notes:
        Открытый ключ показывается пользователю один раз, в БД хранится `key_hash`.

    Examples:
        >>> material.prefix.startswith("shub_")
        True
    """

    model_config = ConfigDict(frozen=True)

    plain_key: str
    prefix: str
    key_hash: str


class ValidatedFile(BaseModel):
    """
    Результат проверки загружаемого файла.

    Attributes:
        sanitized_filename: Санитизированное отображаемое имя файла.
        extension: Расширение файла в нижнем регистре с точкой.
        mime_type: Нормализованный MIME-тип из whitelist.
        size_bytes: Размер файла в байтах.

    Notes:
        Содержит санитизированное имя, расширение, нормализованный MIME-тип и размер.

    Examples:
        >>> validated.mime_type
        'application/pdf'
    """

    model_config = ConfigDict(frozen=True)

    sanitized_filename: str
    extension: str
    mime_type: str
    size_bytes: int


class RateLimitResult(BaseModel):
    """
    Результат проверки rate limit по ключу.

    Attributes:
        allowed: Разрешён ли запрос в пределах лимита.
        limit: Максимальное число запросов в окне.
        remaining: Остаток запросов в текущем окне (не меньше нуля).
        reset: Unix-время окончания текущего окна (UTC, секунды).
        retry_after: Через сколько секунд повторить запрос при `429`.

    Notes:
        Заголовки `X-RateLimit-*` строятся из этих полей; `Retry-After`
        добавляется только при отказе.

    Examples:
        >>> result.remaining
        0
    """

    model_config = ConfigDict(frozen=True)

    allowed: bool
    limit: int
    remaining: int
    reset: int
    retry_after: int | None = None

    def build_headers(self) -> dict[str, str]:
        """
        Формирует HTTP-заголовки rate limit для ответа.

        Returns:
            dict[str, str]: Заголовки `X-RateLimit-Limit`, `X-RateLimit-Remaining`,
            `X-RateLimit-Reset` и (при отказе) `Retry-After`.

        Notes:
            Заголовки добавляются и к успешным ответам, и к ответам `429`.

        Examples:
            >>> headers = result.build_headers()
            >>> headers["X-RateLimit-Limit"] == str(result.limit)
            True
        """
        headers: dict[str, str] = {
            RATE_LIMIT_HEADER_LIMIT: str(self.limit),
            RATE_LIMIT_HEADER_REMAINING: str(self.remaining),
            RATE_LIMIT_HEADER_RESET: str(self.reset),
        }

        if self.retry_after is not None:
            headers[RETRY_AFTER_HEADER] = str(self.retry_after)

        return headers
