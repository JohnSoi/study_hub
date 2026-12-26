"""
Структурированное JSON-логирование, редакция секретов и контекст запроса StudyHub.
"""

import json
import logging
import re
import sys
from contextvars import ContextVar, Token
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from .config import settings
from .consts import (
    API_KEY_VALUE_PATTERN,
    AUDIT_LOGGER_NAME,
    BEARER_TOKEN_PATTERN,
    EMAIL_VALUE_PATTERN,
    PHONE_VALUE_PATTERN,
    REDACTED_VALUE,
    REQUEST_ID_PATTERN,
    SECRET_ASSIGNMENT_PATTERN,
    SENSITIVE_LOG_KEY_MARKERS,
    TELEGRAM_TOKEN_PATTERN,
)

_request_id_var: ContextVar[str | None] = ContextVar("studyhub_request_id", default=None)
_STANDARD_LOG_RECORD_ATTRS: frozenset[str] = frozenset(
    logging.LogRecord("", logging.INFO, "", 0, "", (), None).__dict__
) | frozenset({"message", "asctime"})
_RESERVED_CONTEXT_ATTRS: frozenset[str] = frozenset({"request_id", "trace_id", "span_id"})
_IGNORED_EXTRA_KEYS: frozenset[str] = frozenset({"color_message"})
_LOG_VALUE_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (SECRET_ASSIGNMENT_PATTERN, r"\1=[REDACTED]"),
    (BEARER_TOKEN_PATTERN, REDACTED_VALUE),
    (API_KEY_VALUE_PATTERN, REDACTED_VALUE),
    (TELEGRAM_TOKEN_PATTERN, REDACTED_VALUE),
    (EMAIL_VALUE_PATTERN, REDACTED_VALUE),
    (PHONE_VALUE_PATTERN, REDACTED_VALUE),
)


def get_request_id() -> str | None:
    """
    Возвращает идентификатор текущего HTTP-запроса из `ContextVar`.

    Returns:
        str | None: Идентификатор запроса или `None` вне HTTP-запроса.

    Notes:
        Значение задаёт `RequestContextMiddleware` на время обработки запроса,
        чтобы все логи внутри него содержали единый `request_id`.

    Examples:
        >>> request_id = get_request_id()
    """

    return _request_id_var.get()


def set_request_id(request_id: str) -> Token[str | None]:
    """
    Устанавливает идентификатор запроса в контекст текущей задачи.

    Args:
        request_id: Валидированный идентификатор запроса.

    Returns:
        Token[str | None]: Токен для последующего сброса контекста.

    Notes:
        Вызывающая сторона обязана сбросить токен через `reset_request_id`.

    Examples:
        >>> token = set_request_id("req-1")
        >>> reset_request_id(token)
    """

    return _request_id_var.set(request_id)


def reset_request_id(token: Token[str | None]) -> None:
    """
    Сбрасывает идентификатор запроса в контексте к предыдущему значению.

    Args:
        token: Токен, полученный из `set_request_id`.

    Notes:
        Используется в `finally` middleware, чтобы не протекать в следующие задачи.

    Examples:
        >>> token = set_request_id("req-1")
        >>> reset_request_id(token)
    """

    _request_id_var.reset(token)


def resolve_request_id(raw_value: str | None) -> str:
    """
    Валидирует входящий `X-Request-ID` или генерирует новый идентификатор.

    Args:
        raw_value: Значение заголовка `X-Request-ID` или `None`.

    Returns:
        str: Входящий идентификатор при соответствии `^[A-Za-z0-9._-]{1,64}$`,
        иначе новый `uuid4().hex`.

    Notes:
        Некорректные значения не отражаются в логах и заменяются новым UUID.

    Examples:
        >>> resolve_request_id("req-123")
        'req-123'
        >>> len(resolve_request_id("bad id!"))
        32
    """

    if raw_value is not None and REQUEST_ID_PATTERN.match(raw_value):
        return raw_value

    return uuid4().hex


def _is_sensitive_key(key: str) -> bool:
    """Проверяет, относится ли ключ поля к секретам или персональным данным."""

    normalized: str = key.lower()
    return any(marker in normalized for marker in SENSITIVE_LOG_KEY_MARKERS)


def redact_sensitive_text(value: str) -> str:
    """
    Маскирует секреты и персональные данные в строковом значении.

    Args:
        value: Произвольная строка для записи в лог.

    Returns:
        str: Строка, в которой Bearer-токены, API-ключи, Telegram-токены,
        email и телефоны заменены на `[REDACTED]`.

    Notes:
        Паттерны подобраны так, чтобы не затрагивать имена событий и ключи
        метрик; при сомнении значение лучше не логировать вовсе.

    Examples:
        >>> redact_sensitive_text("email user@example.com")
        'email [REDACTED]'
    """

    result: str = value

    for pattern, replacement in _LOG_VALUE_PATTERNS:
        result = pattern.sub(replacement, result)

    return result


def sanitize_log_value(value: Any, *, key: str | None = None) -> Any:
    """
    Рекурсивно очищает значение extra-полей лога от секретов и ПД.

    Args:
        value: Произвольное значение поля.
        key: Необязательное имя поля для проверки на чувствительный ключ.

    Returns:
        Any: Безопасное JSON-совместимое значение; содержимое чувствительных
        ключей заменяется на `[REDACTED]`.

    Notes:
        Словари и списки очищаются рекурсивно; нестроковые объекты
        преобразуются в строку и также проходят редакцию.

    Examples:
        >>> sanitize_log_value("user@example.com")
        '[REDACTED]'
        >>> sanitize_log_value("secret", key="password")
        '[REDACTED]'
    """

    if key is not None and _is_sensitive_key(key):
        return REDACTED_VALUE

    if value is None or isinstance(value, (bool, int, float)):
        return value

    if isinstance(value, str):
        return redact_sensitive_text(value)

    if isinstance(value, dict):
        return {
            str(item_key): sanitize_log_value(item_value, key=str(item_key)) for item_key, item_value in value.items()
        }

    if isinstance(value, (list, tuple, set, frozenset)):
        return [sanitize_log_value(item) for item in value]

    return redact_sensitive_text(str(value))


def get_active_trace_context() -> tuple[str | None, str | None]:
    """
    Возвращает `trace_id` и `span_id` активного OpenTelemetry-спана.

    Returns:
        tuple[str | None, str | None]: Hex-идентификаторы трейса и спана либо
        `(None, None)`, если OpenTelemetry не установлен или активного спана нет.

    Notes:
        Импорт OpenTelemetry выполняется лениво, поэтому при
        `OTEL_ENABLED=false` зависимость может отсутствовать.

    Examples:
        >>> trace_id, span_id = get_active_trace_context()
    """

    try:
        from opentelemetry import trace
        from opentelemetry.trace import Span

        span: Span = trace.get_current_span()
        context: Any = span.get_span_context()
    except Exception:
        return None, None

    if not context.is_valid:
        return None, None

    return format(context.trace_id, "032x"), format(context.span_id, "016x")


def _format_timestamp(created: float) -> str:
    """Преобразует Unix-время записи лога в ISO 8601 UTC с миллисекундами."""

    return datetime.fromtimestamp(created, tz=UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _collect_extra_fields(record: logging.LogRecord) -> dict[str, Any]:
    """Извлекает и очищает нестандартные extra-поля записи лога."""

    fields: dict[str, Any] = {}

    for key, value in record.__dict__.items():
        if key in _STANDARD_LOG_RECORD_ATTRS or key in _RESERVED_CONTEXT_ATTRS or key in _IGNORED_EXTRA_KEYS:
            continue

        fields[key] = sanitize_log_value(value, key=key)

    return fields


class _StudyHubStreamHandler(logging.StreamHandler[Any]):
    """Потоковый JSON-обработчик с маркером для идемпотентной настройки логов."""

    _studyhub_json_handler: bool = True


class JsonLogFormatter(logging.Formatter):
    """
    Форматтер JSON-логов в `stderr` с обязательными полями и редакцией секретов.

    Notes:
        Поля: `timestamp`, `level`, `service`, `logger`, `message`, а также
        `request_id` из контекста запроса, `trace_id`/`span_id` при активном
        OpenTelemetry-спане, `exception` при исключении и очищенные extra-поля.
        Для логгера `studyhub.audit` добавляется признак `audit: true`.

    Examples:
        >>> formatter = JsonLogFormatter()
        >>> record = logging.LogRecord("studyhub.access", logging.INFO, __file__, 1, "studyhub.access", (), None)
        >>> payload = json.loads(formatter.format(record))
        >>> payload["message"]
        'studyhub.access'
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Сериализует запись лога в одну JSON-строку.

        Args:
            record: Запись стандартного `logging`.

        Returns:
            str: JSON-строка с полями записи и отредактированными значениями.

        Notes:
            Значения секретов и ПД маскируются как в сообщении, так и в
            extra-полях и тексте исключения.

        Examples:
            >>> formatter.format(record)
            '{"timestamp": ...}'
        """

        payload: dict[str, Any] = self._build_base_payload(record)
        request_id: str | None = get_request_id()

        if request_id is not None:
            payload["request_id"] = request_id

        trace_id, span_id = get_active_trace_context()

        if trace_id is not None:
            payload["trace_id"] = trace_id

        if span_id is not None:
            payload["span_id"] = span_id

        if record.name == AUDIT_LOGGER_NAME:
            payload.setdefault("audit", True)

        payload.update(_collect_extra_fields(record))
        exception_text: str | None = self._format_exception(record)

        if exception_text is not None:
            payload["exception"] = exception_text

        return json.dumps(payload, ensure_ascii=False, default=str)

    def _build_base_payload(self, record: logging.LogRecord) -> dict[str, Any]:
        """Собирает базовые поля записи лога с редакцией сообщения."""

        message: str = self._format_message(record)

        return {
            "timestamp": _format_timestamp(record.created),
            "level": record.levelname,
            "service": settings.otel_service_name,
            "logger": record.name,
            "message": message,
        }

    def _format_message(self, record: logging.LogRecord) -> str:
        """Возвращает отформатированное и очищенное сообщение записи."""

        try:
            raw_message: str = record.getMessage()
        except Exception:
            raw_message = str(record.msg)

        return redact_sensitive_text(raw_message)

    def _format_exception(self, record: logging.LogRecord) -> str | None:
        """Возвращает очищенный текст исключения записи или `None`."""

        if not record.exc_info:
            return None

        try:
            traceback_text: str = self.formatException(record.exc_info)
        except Exception:
            traceback_text = str(record.exc_info[1])

        return redact_sensitive_text(traceback_text)


def _resolve_log_level(level_name: str) -> int:
    """Возвращает числовой уровень логирования или `INFO` при неизвестном значении."""

    normalized: str = level_name.strip().upper()

    return logging.getLevelNamesMapping().get(normalized, logging.INFO)


def setup_logging() -> None:
    """
    Настраивает JSON-логи в `stderr` для приложения, uvicorn и access-лога.

    Notes:
        Обработчик добавляется к root-логгеру с маркером, чтобы повторный вызов
        не дублировал записи. Штатный `uvicorn.access` отключается: вместо него
        используется безопасный `studyhub.access` из middleware (без IP и query).
        Уровень берётся из `LOG_LEVEL`.

    Examples:
        >>> setup_logging()
    """

    level: int = _resolve_log_level(settings.log_level)
    root_logger: logging.Logger = logging.getLogger()
    root_logger.setLevel(level)

    for handler in list(root_logger.handlers):
        if isinstance(handler, _StudyHubStreamHandler):
            root_logger.removeHandler(handler)

    json_handler: _StudyHubStreamHandler = _StudyHubStreamHandler(sys.stderr)
    json_handler.setFormatter(JsonLogFormatter())
    root_logger.addHandler(json_handler)

    for logger_name in ("uvicorn", "uvicorn.error"):
        uvicorn_logger: logging.Logger = logging.getLogger(logger_name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
        uvicorn_logger.setLevel(logging.NOTSET)

    uvicorn_access_logger: logging.Logger = logging.getLogger("uvicorn.access")
    uvicorn_access_logger.handlers.clear()
    uvicorn_access_logger.disabled = True
    uvicorn_access_logger.propagate = False

    for noisy_logger_name in ("httpx", "httpcore"):
        logging.getLogger(noisy_logger_name).setLevel(logging.WARNING)


__all__ = [
    "JsonLogFormatter",
    "get_active_trace_context",
    "get_request_id",
    "redact_sensitive_text",
    "reset_request_id",
    "resolve_request_id",
    "sanitize_log_value",
    "set_request_id",
    "setup_logging",
]
