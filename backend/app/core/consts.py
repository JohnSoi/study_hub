"""
Общие константы ядра приложения.
"""

import re
from typing import Any, Literal

from fastapi import status

from .types import RateLimitScope

APP_VERSION: str = "0.1.0"
API_V1_PREFIX: str = "/api/v1"
UTF8_ENCODING: str = "utf-8"
HEALTH_STATE_OK: Literal["ok"] = "ok"
HEALTH_STATE_ERROR: Literal["error"] = "error"

NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

DEFAULT_ERROR_CODE: str = "http_error"
DEFAULT_ERROR_MESSAGE: str = "Ошибка запроса."

HTTP_ERROR_DEFAULTS: dict[int, dict[str, str]] = {
    status.HTTP_400_BAD_REQUEST: {"code": "bad_request", "message": "Некорректный запрос."},
    status.HTTP_401_UNAUTHORIZED: {"code": "unauthorized", "message": "Требуется аутентификация."},
    status.HTTP_403_FORBIDDEN: {"code": "forbidden", "message": "Недостаточно прав."},
    status.HTTP_404_NOT_FOUND: {"code": "not_found", "message": "Ресурс не найден."},
    status.HTTP_405_METHOD_NOT_ALLOWED: {"code": "method_not_allowed", "message": "Метод не поддерживается."},
    status.HTTP_409_CONFLICT: {"code": "conflict", "message": "Конфликт состояния ресурса."},
    status.HTTP_412_PRECONDITION_FAILED: {
        "code": "precondition_failed",
        "message": "Ресурс был изменён другим запросом.",
    },
    status.HTTP_413_CONTENT_TOO_LARGE: {"code": "payload_too_large", "message": "Слишком большой запрос."},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {"code": "validation_error", "message": "Некорректные данные запроса."},
    status.HTTP_429_TOO_MANY_REQUESTS: {"code": "rate_limit_exceeded", "message": "Слишком много запросов."},
    status.HTTP_500_INTERNAL_SERVER_ERROR: {"code": "internal_error", "message": "Внутренняя ошибка сервера."},
    status.HTTP_503_SERVICE_UNAVAILABLE: {"code": "service_unavailable", "message": "Сервис временно недоступен."},
}
DEFAULT_HTTP_DETAILS: dict[str, Any] = {}

PASSWORD_MIN_LENGTH: int = 15
PASSWORD_MAX_LENGTH: int = 128
DUMMY_PASSWORD: str = "studyhub-dummy-password-for-timing-equalization"

SLUG_MIN_LENGTH: int = 3
SLUG_MAX_LENGTH: int = 64
SLUG_PATTERN: re.Pattern[str] = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SLUG_ALLOWED_PATTERN: re.Pattern[str] = re.compile(r"[^a-z0-9]+")
CYRILLIC_TRANSLITERATION: dict[str, str] = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "e",
    "ж": "zh",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "kh",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "sch",
    "ъ": "",
    "ы": "y",
    "ь": "",
    "э": "e",
    "ю": "yu",
    "я": "ya",
}
RESERVED_SLUGS: frozenset[str] = frozenset(
    {
        "admin",
        "api",
        "assets",
        "auth",
        "branches",
        "calendar",
        "courses",
        "devices",
        "docs",
        "feed",
        "groups",
        "health",
        "invoices",
        "leads",
        "login",
        "logout",
        "mcp",
        "me",
        "meta",
        "metrics",
        "moderation",
        "notifications",
        "openapi.json",
        "payments",
        "public",
        "redoc",
        "refresh",
        "register",
        "reviews",
        "static",
        "teachers",
    }
)

URL_MAX_LENGTH: int = 2048
ALLOWED_URL_SCHEMES: frozenset[str] = frozenset({"http", "https"})

FILENAME_MAX_LENGTH: int = 255
FORBIDDEN_FILENAME_CHARS: frozenset[str] = frozenset('<>:"|?*')
BYTES_IN_MEGABYTE: int = 1024 * 1024
ALLOWED_UPLOAD_MIME_TYPES: dict[str, frozenset[str]] = {
    "application/pdf": frozenset({".pdf"}),
    "application/msword": frozenset({".doc"}),
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": frozenset({".docx"}),
    "application/vnd.ms-excel": frozenset({".xls"}),
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": frozenset({".xlsx"}),
    "application/vnd.ms-powerpoint": frozenset({".ppt"}),
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": frozenset({".pptx"}),
    "text/plain": frozenset({".txt"}),
    "text/csv": frozenset({".csv"}),
    "image/jpeg": frozenset({".jpg", ".jpeg"}),
    "image/png": frozenset({".png"}),
    "image/gif": frozenset({".gif"}),
    "image/webp": frozenset({".webp"}),
    "application/zip": frozenset({".zip"}),
    "audio/mpeg": frozenset({".mp3"}),
    "video/mp4": frozenset({".mp4"}),
}

API_KEY_ALPHABET: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
IP_HASH_SEPARATOR: str = ":"

RATE_LIMIT_HEADER_LIMIT: str = "X-RateLimit-Limit"
RATE_LIMIT_HEADER_REMAINING: str = "X-RateLimit-Remaining"
RATE_LIMIT_HEADER_RESET: str = "X-RateLimit-Reset"
RETRY_AFTER_HEADER: str = "Retry-After"
RATE_LIMIT_KEY_PREFIXES: dict[RateLimitScope, str] = {
    RateLimitScope.PUBLIC: "rl:public:",
    RateLimitScope.AUTH: "rl:auth:",
    RateLimitScope.USER: "rl:user:",
    RateLimitScope.API_KEY: "rl:apikey:",
    RateLimitScope.API_KEY_CREATE: "rl:apikey:create:",
    RateLimitScope.UPLOAD: "rl:upload:",
    RateLimitScope.QUIZ_START: "rl:quiz:start:",
    RateLimitScope.REQUEST: "rl:request:",
    RateLimitScope.MAKEUP: "rl:makeup:",
    RateLimitScope.PASSWORD_ATTEMPT: "rl:pwd:",
    RateLimitScope.REDIRECT: "rl:redir:",
    RateLimitScope.LEAD: "rl:lead:",
}
CATALOG_PUBLIC_VERSION_KEY: str = "catalog:public:version"
CATALOG_PUBLIC_KEY_PREFIX: str = "catalog:public:"

REQUEST_ID_HEADER: str = "X-Request-ID"
REQUEST_ID_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
ACCESS_LOGGER_NAME: str = "studyhub.access"
ACCESS_LOG_MESSAGE: str = "studyhub.access"
AUDIT_LOGGER_NAME: str = "studyhub.audit"
REDACTED_VALUE: str = "[REDACTED]"
SENSITIVE_LOG_KEY_MARKERS: tuple[str, ...] = (
    "password",
    "token",
    "authorization",
    "cookie",
    "secret",
    "api_key",
    "api-key",
    "apikey",
    "plain_key",
    "credential",
    "fcm_token",
    "telegram",
    "phone",
    "email",
)
BEARER_TOKEN_PATTERN: re.Pattern[str] = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
SECRET_ASSIGNMENT_PATTERN: re.Pattern[str] = re.compile(
    r"(?i)\b(password|token|secret|api[_-]?key|plain_key|credential|authorization|cookie|fcm_token|telegram)"
    r"\s*[=:]\s*[^\s,;]+"
)
API_KEY_VALUE_PATTERN: re.Pattern[str] = re.compile(r"\bshub_[A-Za-z0-9_-]{8,}\b")
EMAIL_VALUE_PATTERN: re.Pattern[str] = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_VALUE_PATTERN: re.Pattern[str] = re.compile(r"(?<!\d)(?:\+?\d[\s\-()]*){10,15}(?!\d)")
TELEGRAM_TOKEN_PATTERN: re.Pattern[str] = re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b")
METRICS_PATH: str = "/metrics"
METRICS_NAMESPACE: str = "studyhub"

PRODUCTION_ENVIRONMENT: str = "production"
PRODUCTION_SECRET_MIN_LENGTHS: dict[str, int] = {
    "jwt_secret_key": 32,
    "ip_hash_salt": 32,
    "postgres_password": 16,
    "grafana_admin_password": 16,
}
PRODUCTION_REQUIRED_SECRETS: tuple[str, ...] = (
    "jwt_secret_key",
    "ip_hash_salt",
    "field_encryption_key",
    "postgres_password",
)
PRODUCTION_PLACEHOLDER_MARKERS: tuple[str, ...] = (
    "change-me",
    "change_me",
    "changeme",
    "placeholder",
    "dummy",
    "example",
    "studyhub",
)
PRODUCTION_WEAK_SECRET_VALUES: frozenset[str] = frozenset(
    {
        "secret",
        "password",
        "password123",
        "admin",
        "test",
        "default",
        "change",
    }
)
RATE_LIMIT_LUA_SCRIPT: str = """
local now = redis.call('TIME')
local now_seconds = tonumber(now[1])
local current = redis.call('INCR', KEYS[1])
local ttl = redis.call('TTL', KEYS[1])
if current == 1 or ttl < 0 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
    ttl = tonumber(ARGV[1])
end
local reset_at = now_seconds + ttl
return {current, ttl, reset_at}
"""
