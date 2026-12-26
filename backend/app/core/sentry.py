"""
Опциональная интеграция Sentry/GlitchTip для backend без сбора персональных данных.
"""

from typing import Any
from urllib.parse import urlsplit, urlunsplit

from .config import settings
from .logging import get_request_id, sanitize_log_value

_SENTRY_SENSITIVE_HEADERS: frozenset[str] = frozenset(
    {
        "authorization",
        "cookie",
        "set-cookie",
        "proxy-authorization",
        "x-api-key",
        "x-forwarded-for",
        "x-real-ip",
        "forwarded",
    }
)
_sentry_enabled: bool = False


def _clean_url(url: str) -> str:
    """Удаляет query string и fragment из URL перед отправкой в Sentry."""

    parts = urlsplit(url)

    if not parts.scheme or not parts.netloc:
        return url.split("?", 1)[0].split("#", 1)[0]

    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def _clean_headers(headers: Any) -> dict[str, Any]:
    """Удаляет чувствительные заголовки запроса из события Sentry."""

    if not isinstance(headers, dict):
        return {}

    cleaned: dict[str, Any] = {}

    for key, value in headers.items():
        if str(key).lower() in _SENTRY_SENSITIVE_HEADERS:
            continue

        cleaned[str(key)] = sanitize_log_value(value, key=str(key))

    return cleaned


def _clean_request(request: Any) -> Any:
    """Очищает интерфейс HTTP-запроса Sentry от тел, cookie, query и заголовков."""

    if not isinstance(request, dict):
        return sanitize_log_value(request)

    cleaned: dict[str, Any] = dict(request)

    for field in ("data", "cookies", "query_string", "env", "body"):
        cleaned.pop(field, None)

    url: Any = cleaned.get("url")

    if isinstance(url, str):
        cleaned["url"] = _clean_url(url)

    if "headers" in cleaned:
        cleaned["headers"] = _clean_headers(cleaned["headers"])

    return sanitize_log_value(cleaned)


def _clean_breadcrumb_value(breadcrumb: Any) -> Any:
    """Очищает одну хлебную крошку Sentry от тел запросов и секретов."""

    if not isinstance(breadcrumb, dict):
        return sanitize_log_value(breadcrumb)

    cleaned: dict[str, Any] = dict(breadcrumb)
    cleaned.pop("data", None)

    for field in ("request", "response"):
        value: Any = cleaned.get(field)

        if isinstance(value, dict):
            cleaned[field] = _clean_request(value)

    return sanitize_log_value(cleaned)


def _clean_breadcrumbs(breadcrumbs: Any) -> Any:
    """Очищает список хлебных крошек события Sentry."""

    if not isinstance(breadcrumbs, dict):
        return sanitize_log_value(breadcrumbs)

    cleaned: dict[str, Any] = dict(breadcrumbs)
    values: Any = cleaned.get("values")

    if isinstance(values, list):
        cleaned["values"] = [_clean_breadcrumb_value(item) for item in values]

    return sanitize_log_value(cleaned)


def sanitize_sentry_event(
    event: dict[str, Any],
    hint: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Очищает событие Sentry от секретов, заголовков, тел запросов и query string.

    Args:
        event: Словарь события Sentry, подготовленный SDK.
        hint: Необязательный словарь подсказок Sentry (не изменяется).

    Returns:
        dict[str, Any]: Очищенное событие с тегом `request_id` при наличии
        контекста запроса.

    Notes:
        Тела запросов, cookie, query string и чувствительные заголовки
        удаляются; строковые значения и extra проходят `sanitize_log_value`.
        Функция не отправляет событие и безопасна для юнит-тестов.

    Examples:
        >>> safe = sanitize_sentry_event({"request": {"url": "https://x.test/a?token=1"}})
        >>> safe["request"]["url"]
        'https://x.test/a'
    """

    del hint
    sanitized: dict[str, Any] = sanitize_log_value(dict(event))

    if "request" in sanitized:
        sanitized["request"] = _clean_request(sanitized["request"])

    if "breadcrumbs" in sanitized:
        sanitized["breadcrumbs"] = _clean_breadcrumbs(sanitized["breadcrumbs"])

    raw_tags: Any = sanitized.get("tags")
    tags: dict[str, Any] = dict(raw_tags) if isinstance(raw_tags, dict) else {}
    request_id: str | None = get_request_id()

    if request_id is not None:
        tags["request_id"] = request_id

    if tags:
        sanitized["tags"] = tags

    return sanitized


def _sentry_before_send(event: Any, hint: dict[str, Any]) -> Any:
    """Адаптер `before_send` Sentry с очисткой события."""

    return sanitize_sentry_event(event, hint)


def setup_sentry() -> None:
    """
    Инициализирует Sentry/GlitchTip, только если задан `SENTRY_DSN`.

    Notes:
        При пустом DSN интеграция полностью отключена и `sentry_sdk` не
        импортируется. Включена отправка без PII (`send_default_pii=False`),
        очистка событий через `sanitize_sentry_event` и тег `request_id`.

    Examples:
        >>> setup_sentry()
    """

    global _sentry_enabled

    if not settings.sentry_dsn:
        _sentry_enabled = False
        return

    import sentry_sdk

    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        release=settings.sentry_release,
        traces_sample_rate=max(0.0, min(1.0, settings.sentry_traces_sample_rate)),
        send_default_pii=False,
        before_send=_sentry_before_send,
        before_send_transaction=_sentry_before_send,
    )
    _sentry_enabled = True


def set_sentry_request_id(request_id: str) -> None:
    """
    Привязывает идентификатор запроса к текущему scope Sentry.

    Args:
        request_id: Валидированный `X-Request-ID` запроса.

    Notes:
        При отключённом Sentry (пустой `SENTRY_DSN`) ничего не делает
        и не импортирует SDK.

    Examples:
        >>> set_sentry_request_id("req-1")
    """

    if not _sentry_enabled:
        return

    import sentry_sdk

    sentry_sdk.set_tag("request_id", request_id)


def is_sentry_enabled() -> bool:
    """
    Возвращает признак инициализированной интеграции Sentry.

    Returns:
        bool: `True`, если `setup_sentry` включил интеграцию.

    Examples:
        >>> enabled = is_sentry_enabled()
    """

    return _sentry_enabled


__all__ = [
    "is_sentry_enabled",
    "sanitize_sentry_event",
    "set_sentry_request_id",
    "setup_sentry",
]
