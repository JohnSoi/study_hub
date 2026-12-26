"""
ASGI-middleware сквозного `X-Request-ID`, access-лога и HTTP-метрик StudyHub.
"""

import logging
import time
from typing import Any

from fastapi import status
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .consts import ACCESS_LOG_MESSAGE, ACCESS_LOGGER_NAME, REQUEST_ID_HEADER
from .logging import reset_request_id, resolve_request_id, set_request_id
from .metrics import observe_http_request
from .sentry import set_sentry_request_id

_access_logger = logging.getLogger(ACCESS_LOGGER_NAME)


class RequestContextMiddleware:
    """
    Назначает `X-Request-ID`, пишет безопасный access-лог и учитывает HTTP-метрики.

    Notes:
        Принимает валидный входящий `X-Request-ID` или генерирует новый UUID,
        возвращает его в заголовке ответа и сохраняет в `ContextVar` на время
        запроса. Access-лог `studyhub.access` содержит метод, шаблон пути,
        статус и длительность, но не query string, заголовки, тело и IP.
        Метка `route` в метриках — шаблон маршрута или `unmatched`.

    Examples:
        >>> application.add_middleware(RequestContextMiddleware)
    """

    def __init__(self, app: ASGIApp) -> None:
        """
        Сохраняет оборачиваемое ASGI-приложение.

        Args:
            app: Внутреннее ASGI-приложение.

        Notes:
            Экземпляр создаётся FastAPI при добавлении middleware в приложение.

        Examples:
            >>> middleware = RequestContextMiddleware(application)
        """

        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """
        Обрабатывает ASGI-событие, добавляя контекст запроса и наблюдаемость.

        Args:
            scope: ASGI-scope запроса или события.
            receive: ASGI-функция приёма сообщений.
            send: ASGI-функция отправки сообщений.

        Notes:
            Для не-HTTP событий middleware передаёт управление без изменений.
            Ошибки не перехватываются: ответ `500` формируют обработчики ошибок.

        Examples:
            >>> await middleware(scope, receive, send)
        """

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id: str = resolve_request_id(Headers(scope=scope).get(REQUEST_ID_HEADER))
        state: dict[str, Any] = scope.setdefault("state", {})
        state["request_id"] = request_id
        token = set_request_id(request_id)
        set_sentry_request_id(request_id)
        started_at: float = time.perf_counter()
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

        async def send_with_request_id(message: Message) -> None:
            """Добавляет `X-Request-ID` в стартовое сообщение HTTP-ответа."""
            nonlocal status_code

            if message["type"] == "http.response.start":
                status_code = int(message["status"])
                response_headers: MutableHeaders = MutableHeaders(scope=message)
                response_headers[REQUEST_ID_HEADER] = request_id

            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            try:
                self._finalize_request(scope, status_code, started_at)
            finally:
                reset_request_id(token)

    def _finalize_request(self, scope: Scope, status_code: int, started_at: float) -> None:
        """Учитывает метрики и пишет безопасную запись access-лога."""

        duration_seconds: float = max(0.0, time.perf_counter() - started_at)
        method: str = str(scope.get("method", "")).upper() or "UNKNOWN"
        route_label: str = self._resolve_route_label(scope)
        observe_http_request(method, route_label, status_code, duration_seconds)
        access_path: str = route_label if route_label != "unmatched" else str(scope.get("path", ""))
        _access_logger.info(
            ACCESS_LOG_MESSAGE,
            extra={
                "method": method,
                "path": access_path,
                "status": status_code,
                "duration_ms": round(duration_seconds * 1000.0, 2),
            },
        )

    def _resolve_route_label(self, scope: Scope) -> str:
        """Возвращает шаблон маршрута или `unmatched` для несопоставленных путей."""

        route: Any = scope.get("route")
        route_path: Any = getattr(route, "path", None)

        if route_path:
            return str(route_path)

        return "unmatched"


__all__ = ["RequestContextMiddleware"]
