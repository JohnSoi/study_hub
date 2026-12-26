"""
Тесты наблюдаемости: JSON-логи, редакция секретов, X-Request-ID, access-лог и метрики.
"""

import json
import logging
import sys
from typing import Any

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.core import (
    REQUEST_ID_HEADER,
    JsonLogFormatter,
    RequestContextMiddleware,
    get_request_id,
    is_sentry_enabled,
    is_tracing_enabled,
    record_background_error,
    record_cache_request,
    record_lesson_rescheduled,
    record_makeup_result,
    record_mcp_tool_call,
    record_meeting_link_missing,
    record_notification_delivery,
    record_payment,
    record_rate_limit_exceeded,
    redact_sensitive_text,
    register_exception_handlers,
    reset_request_id,
    resolve_request_id,
    sanitize_log_value,
    sanitize_sentry_event,
    set_outbox_lag_seconds,
    set_request_id,
    set_sentry_request_id,
    settings,
    setup_logging,
    setup_sentry,
    setup_tracing,
    shutdown_tracing,
)


class _CaptureHandler(logging.Handler):
    """Обработчик логов, сохраняющий отформатированные JSON-строки в памяти."""

    def __init__(self) -> None:
        """Инициализирует пустой список захваченных строк."""
        super().__init__()
        self.formatted: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        """Сохраняет отформатированную запись в список."""
        self.formatted.append(self.format(record))


def test_resolve_request_id_validates_and_generates() -> None:
    """Проверяет пропуск валидного X-Request-ID и генерацию UUID для невалидного."""
    assert resolve_request_id("req-123_ABC.xy") == "req-123_ABC.xy"
    assert resolve_request_id("a" * 64) == "a" * 64

    for invalid in (None, "", "with space", "slash/value", "a" * 65, "кириллица"):
        generated: str = resolve_request_id(invalid)
        assert generated != invalid
        assert len(generated) == 32
        assert all(char in "0123456789abcdef" for char in generated)


def test_redaction_helpers_mask_secrets_and_pii() -> None:
    """Проверяет маскирование секретов, ПД и чувствительных ключей в значениях."""
    text: str = redact_sensitive_text(
        "password=topsecret email user@example.com Bearer abc.def.ghi shub_abcdefgh12345678 "
        "+7 (900) 123-45-67 token: value"
    )

    for leaked in ("topsecret", "user@example.com", "abc.def.ghi", "shub_abcdefgh12345678", "123-45-67", "value"):
        assert leaked not in text

    assert "[REDACTED]" in text
    assert sanitize_log_value("secret", key="password") == "[REDACTED]"
    assert sanitize_log_value("user@example.com", key="email") == "[REDACTED]"
    assert sanitize_log_value({"email": "user@example.com", "safe": "ok", "nested": ["+79001234567"]}) == {
        "email": "[REDACTED]",
        "safe": "ok",
        "nested": ["[REDACTED]"],
    }
    assert sanitize_log_value("ok", key="notes") == "ok"


def test_json_formatter_fields_audit_and_extra_redaction() -> None:
    """Проверяет поля JSON-лога, флаг аудита, request_id и очистку extra-полей."""
    token = set_request_id("req-42")

    try:
        logger: logging.Logger = logging.getLogger("studyhub.audit")
        record: logging.LogRecord = logger.makeRecord(
            "studyhub.audit",
            logging.INFO,
            __file__,
            1,
            "Login %s",
            ("user@example.com password=topsecret Bearer abc.def shub_abcdefgh12345678",),
            None,
            extra={
                "event": "auth.login",
                "details": {
                    "password": "topsecret",
                    "email": "user@example.com",
                    "phone": "+79001234567",
                    "fcm_token": "push-token",
                    "telegram": "chat-1",
                    "note": "user@example.com",
                    "ok": "safe",
                    "attempts": 3,
                },
                "attempts": 2,
            },
        )
        payload: dict[str, Any] = json.loads(JsonLogFormatter().format(record))
    finally:
        reset_request_id(token)

    assert payload["timestamp"].endswith("Z")
    assert payload["level"] == "INFO"
    assert payload["service"] == "studyhub-backend"
    assert payload["logger"] == "studyhub.audit"
    assert payload["request_id"] == "req-42"
    assert payload["audit"] is True
    assert payload["event"] == "auth.login"
    assert payload["attempts"] == 2
    assert "[REDACTED]" in payload["message"]

    for leaked in ("user@example.com", "topsecret", "abc.def", "shub_abcdefgh12345678"):
        assert leaked not in payload["message"]

    details: dict[str, Any] = payload["details"]

    for key in ("password", "email", "phone", "fcm_token", "telegram", "note"):
        assert details[key] == "[REDACTED]"

    assert details["ok"] == "safe"
    assert details["attempts"] == 3
    assert get_request_id() is None


def test_json_formatter_exception_and_trace_context(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет редакцию текста исключения и trace_id/span_id активного спана."""
    try:
        raise RuntimeError("failed for user@example.com token=topsecret")
    except RuntimeError:
        record: logging.LogRecord = logging.LogRecord(
            "app.test",
            logging.ERROR,
            __file__,
            1,
            "studyhub.internal_error",
            (),
            sys.exc_info(),
        )

    monkeypatch.setattr(
        "app.core.logging.get_active_trace_context",
        lambda: ("4bf92f3577b34da6a3ce929d0e0e4736", "00f067aa0ba902b7"),
    )
    payload: dict[str, Any] = json.loads(JsonLogFormatter().format(record))

    assert payload["trace_id"] == "4bf92f3577b34da6a3ce929d0e0e4736"
    assert payload["span_id"] == "00f067aa0ba902b7"
    assert "exception" in payload
    assert "RuntimeError" in payload["exception"]
    assert "user@example.com" not in payload["exception"]
    assert "topsecret" not in payload["exception"]


def test_setup_logging_writes_json_and_disables_uvicorn_access(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет настройку JSON-логов в stderr и отключение небезопасного uvicorn.access."""
    root_logger: logging.Logger = logging.getLogger()
    original_handlers: list[logging.Handler] = list(root_logger.handlers)
    original_level: int = root_logger.level
    uvicorn_access: logging.Logger = logging.getLogger("uvicorn.access")
    original_access_disabled: bool = uvicorn_access.disabled

    try:
        setup_logging()
        setup_logging()
        logging.getLogger("studyhub.test").warning("hello %s", "user@example.com")
        captured_lines: list[str] = [line for line in capsys.readouterr().err.splitlines() if line.strip()]
        payload: dict[str, Any] = json.loads(captured_lines[-1])
        disabled_during_setup: bool = uvicorn_access.disabled
        json_handler_count: int = sum(
            1 for item in root_logger.handlers if getattr(item, "_studyhub_json_handler", False)
        )
    finally:
        root_logger.handlers = original_handlers
        root_logger.setLevel(original_level)
        uvicorn_access.disabled = original_access_disabled

    assert payload["level"] == "WARNING"
    assert payload["logger"] == "studyhub.test"
    assert payload["message"] == "hello [REDACTED]"
    assert payload["service"] == "studyhub-backend"
    assert disabled_during_setup is True
    assert json_handler_count == 1


def test_access_log_contains_request_id_without_query_or_headers(client: TestClient) -> None:
    """Проверяет X-Request-ID и безопасное содержимое access-лога на реальном запросе."""
    capture: _CaptureHandler = _CaptureHandler()
    capture.setFormatter(JsonLogFormatter())
    access_logger: logging.Logger = logging.getLogger("studyhub.access")
    original_level: int = access_logger.level
    access_logger.addHandler(capture)
    access_logger.setLevel(logging.INFO)

    try:
        response = client.get(
            "/health?token=secret-query&email=user%40example.com",
            headers={
                "X-Request-ID": "req-access-1",
                "Authorization": "Bearer secret-header",
            },
        )
    finally:
        access_logger.removeHandler(capture)
        access_logger.setLevel(original_level)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers[REQUEST_ID_HEADER] == "req-access-1"
    assert capture.formatted

    payload: dict[str, Any] = json.loads(capture.formatted[-1])
    serialized: str = capture.formatted[-1]

    assert payload["logger"] == "studyhub.access"
    assert payload["message"] == "studyhub.access"
    assert payload["request_id"] == "req-access-1"
    assert payload["method"] == "GET"
    assert payload["path"] == "/health"
    assert payload["status"] == status.HTTP_200_OK
    assert isinstance(payload["duration_ms"], (int, float))

    for leaked in ("secret-query", "example.com", "secret-header", "testclient"):
        assert leaked not in serialized


def test_request_id_generated_for_invalid_header(client: TestClient) -> None:
    """Проверяет замену невалидного X-Request-ID новым UUID и возврат его в ответе."""
    response = client.get("/health", headers={"X-Request-ID": "bad id with spaces"})
    generated: str = response.headers[REQUEST_ID_HEADER]

    assert generated != "bad id with spaces"
    assert len(generated) == 32
    assert all(char in "0123456789abcdef" for char in generated)


def test_metrics_endpoint_is_internal_and_exposes_metrics(client: TestClient) -> None:
    """Проверяет внутренний /metrics вне OpenAPI и наличие всех метрик §23.2."""
    client.get("/health")
    record_lesson_rescheduled("academic_head")
    record_makeup_result("booked")
    record_payment("card_terminal")
    record_notification_delivery("email", "sent")
    set_outbox_lag_seconds(12.5)
    record_rate_limit_exceeded("auth")
    record_cache_request("catalog", "hit")
    record_mcp_tool_call("list_courses", "ok")
    record_background_error("notification_worker")
    record_meeting_link_missing()

    response = client.get("/metrics")
    openapi_paths: dict[str, Any] = client.get("/openapi.json").json()["paths"]

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"].startswith("text/plain")
    assert "/metrics" not in openapi_paths

    metrics_text: str = response.text

    for metric_name in (
        "studyhub_http_requests_total",
        "studyhub_http_request_duration_seconds",
        "studyhub_lessons_rescheduled_total",
        "studyhub_makeups_total",
        "studyhub_payments_total",
        "studyhub_notifications_total",
        "studyhub_outbox_lag_seconds",
        "studyhub_rate_limit_exceeded_total",
        "studyhub_cache_requests_total",
        "studyhub_mcp_tool_calls_total",
        "studyhub_background_errors_total",
        "studyhub_meeting_link_missing_total",
    ):
        assert metric_name in metrics_text

    assert 'route="/health"' in metrics_text
    assert 'initiated_by_role="academic_head"' in metrics_text
    assert 'result="booked"' in metrics_text
    assert 'method="card_terminal"' in metrics_text
    assert 'channel="email"' in metrics_text
    assert 'scope="auth"' in metrics_text
    assert 'cache="catalog"' in metrics_text
    assert 'tool="list_courses"' in metrics_text
    assert 'task="notification_worker"' in metrics_text
    assert "studyhub_outbox_lag_seconds 12.5" in metrics_text


def test_sentry_sanitizer_removes_headers_bodies_and_queries() -> None:
    """Проверяет очистку события Sentry от заголовков, тел, query и ПД."""
    token = set_request_id("req-sentry")

    try:
        safe: dict[str, Any] = sanitize_sentry_event(
            {
                "request": {
                    "url": "https://api.example.com/api/v1/courses?token=abc&email=user@example.com",
                    "data": {"password": "topsecret"},
                    "cookies": {"refresh": "cookie-value"},
                    "query_string": "token=abc",
                    "headers": {
                        "Authorization": "Bearer topsecret",
                        "Cookie": "refresh=cookie-value",
                        "X-Api-Key": "secret-key",
                        "X-Forwarded-For": "203.0.113.10",
                        "User-Agent": "pytest-agent",
                    },
                },
                "extra": {
                    "user_email": "user@example.com",
                    "password": "topsecret",
                    "safe": "ok",
                },
                "breadcrumbs": {
                    "values": [
                        {
                            "message": "GET /api?token=abc",
                            "data": {"body": "topsecret"},
                            "request": {
                                "url": "https://api.example.com/other?b=1",
                                "data": {"payload": "topsecret"},
                                "headers": {"Authorization": "Bearer topsecret", "Accept": "application/json"},
                            },
                        }
                    ]
                },
                "tags": {"environment": "test"},
            }
        )
    finally:
        reset_request_id(token)

    request: dict[str, Any] = safe["request"]
    assert request["url"] == "https://api.example.com/api/v1/courses"
    assert "data" not in request
    assert "cookies" not in request
    assert "query_string" not in request
    assert request["headers"] == {"User-Agent": "pytest-agent"}
    assert safe["extra"]["user_email"] == "[REDACTED]"
    assert safe["extra"]["password"] == "[REDACTED]"
    assert safe["extra"]["safe"] == "ok"

    breadcrumb: dict[str, Any] = safe["breadcrumbs"]["values"][0]
    assert "data" not in breadcrumb
    assert "abc" not in breadcrumb["message"]
    assert breadcrumb["request"]["url"] == "https://api.example.com/other"
    assert "data" not in breadcrumb["request"]
    assert breadcrumb["request"]["headers"] == {"Accept": "application/json"}
    assert safe["tags"] == {"environment": "test", "request_id": "req-sentry"}

    serialized: str = json.dumps(safe)
    for leaked in ("topsecret", "cookie-value", "secret-key", "203.0.113.10", "user@example.com", "token=abc"):
        assert leaked not in serialized


def test_sentry_initialization_only_with_dsn(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет отключение Sentry без DSN и параметры инициализации при непустом DSN."""
    import sentry_sdk

    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(sentry_sdk, "init", lambda **kwargs: calls.append(kwargs))
    monkeypatch.setattr(settings, "sentry_dsn", "")
    setup_sentry()
    assert is_sentry_enabled() is False
    set_sentry_request_id("req-disabled")
    assert calls == []

    monkeypatch.setattr(settings, "sentry_dsn", "https://public@example.invalid/1")
    setup_sentry()

    try:
        assert is_sentry_enabled() is True
        assert len(calls) == 1
        assert calls[0]["dsn"] == "https://public@example.invalid/1"
        assert calls[0]["send_default_pii"] is False
        assert calls[0]["before_send"] is not None
        assert calls[0]["before_send_transaction"] is not None
    finally:
        monkeypatch.setattr(settings, "sentry_dsn", "")
        setup_sentry()

    assert is_sentry_enabled() is False


def test_tracing_disabled_is_noop() -> None:
    """Проверяет, что при выключенном OTEL трейсинг не инициализируется."""
    assert settings.otel_enabled is False
    application: FastAPI = FastAPI()
    setup_tracing(application)
    shutdown_tracing()
    assert is_tracing_enabled() is False


def test_unhandled_error_returns_request_id_header() -> None:
    """Проверяет заголовок X-Request-ID и единый формат на необработанной ошибке `500`."""
    application: FastAPI = FastAPI()
    register_exception_handlers(application)
    application.add_middleware(RequestContextMiddleware)

    @application.get("/boom")
    async def boom() -> dict[str, str]:
        """Имитирует необработанное исключение обработчика."""
        raise RuntimeError("token=topsecret user@example.com")

    with TestClient(application, raise_server_exceptions=False) as test_client:
        response = test_client.get("/boom", headers={"X-Request-ID": "req-boom"})

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.headers[REQUEST_ID_HEADER] == "req-boom"
    assert response.json()["error"]["code"] == "internal_error"
