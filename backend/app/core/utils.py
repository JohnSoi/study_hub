"""
Обработчики ошибок и единый формат ошибок HTTP API.
"""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .consts import (
    DEFAULT_ERROR_CODE,
    DEFAULT_ERROR_MESSAGE,
    DEFAULT_HTTP_DETAILS,
    HTTP_ERROR_DEFAULTS,
    REQUEST_ID_HEADER,
)
from .exceptions import AppError
from .logging import get_request_id

logger = logging.getLogger(__name__)


def get_rate_limit_headers(request: Request) -> dict[str, str]:
    """
    Возвращает сохранённые в состоянии запроса заголовки rate limit.

    Args:
        request: Текущий HTTP-запрос FastAPI.

    Returns:
        dict[str, str]: Заголовки лимита, сохранённые зависимостью rate limit,
        либо пустой словарь.

    Notes:
        Позволяет сохранять `X-RateLimit-*` и `Retry-After` на ответах,
        сформированных обработчиками исключений.

    Examples:
        >>> get_rate_limit_headers(request)
        {}
    """
    stored: Any = getattr(request.state, "rate_limit_headers", None)

    if not isinstance(stored, dict):
        return {}

    return {str(key): str(value) for key, value in stored.items()}


def resolve_http_error(status_code: int, detail: Any = None) -> dict[str, Any]:
    """
    Формирует тело ошибки единого формата по HTTP-статусу и деталям.

    Args:
        status_code: HTTP-статус ошибки.
        detail: Детали из `HTTPException`: строка или словарь с `code`,
            `message`, `details`.

    Returns:
        dict[str, Any]: Словарь `{"error": {"code", "message", "details"}}`.

    Notes:
        Для известных статусов используются русскоязычные сообщения по умолчанию,
        чтобы не раскрывать технические детали фреймворка. Словарь `detail`
        позволяет явно задать код, сообщение и безопасные детали.

    Examples:
        >>> payload = resolve_http_error(status.HTTP_404_NOT_FOUND)
        >>> payload["error"]["code"]
        'not_found'
    """
    status_defaults: dict[str, str] = HTTP_ERROR_DEFAULTS.get(
        status_code,
        {"code": DEFAULT_ERROR_CODE, "message": DEFAULT_ERROR_MESSAGE},
    )
    error: dict[str, Any] = {
        "code": status_defaults["code"],
        "message": status_defaults["message"],
        "details": dict(DEFAULT_HTTP_DETAILS),
    }

    if isinstance(detail, dict):
        raw_code: Any = detail.get("code")
        raw_message: Any = detail.get("message")
        raw_details: Any = detail.get("details")
        error["code"] = str(raw_code) if raw_code else error["code"]
        error["message"] = str(raw_message) if raw_message else error["message"]
        error["details"] = dict(raw_details) if isinstance(raw_details, dict) else error["details"]
    elif isinstance(detail, str) and status_code not in HTTP_ERROR_DEFAULTS:
        error["message"] = detail

    return {"error": error}


async def _app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Преобразует доменное исключение в JSON-ответ единого формата."""
    content: dict[str, Any] = {
        "error": {
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
        }
    }
    headers: dict[str, str] = get_rate_limit_headers(request)
    headers.update(exc.headers)

    return JSONResponse(status_code=exc.status_code, content=content, headers=headers or None)


async def _validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Преобразует ошибку валидации Pydantic в единый формат без исходных значений."""
    fields: list[dict[str, str]] = []

    for error in exc.errors():
        location: list[str] = [str(item) for item in error.get("loc", ())]
        fields.append(
            {
                "loc": ".".join(location),
                "message": str(error.get("msg", "")),
                "type": str(error.get("type", "")),
            }
        )

    content: dict[str, Any] = {
        "error": {
            "code": "validation_error",
            "message": "Некорректные данные запроса.",
            "details": {"fields": fields},
        }
    }
    headers: dict[str, str] = get_rate_limit_headers(request)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=content,
        headers=headers or None,
    )


async def _http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Преобразует `HTTPException` Starlette/FastAPI в единый формат ошибки."""
    content: dict[str, Any] = resolve_http_error(exc.status_code, exc.detail)
    headers: dict[str, str] = get_rate_limit_headers(request)

    if exc.headers:
        headers.update(exc.headers)

    return JSONResponse(status_code=exc.status_code, content=content, headers=headers or None)


async def _unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Логирует необработанное исключение и возвращает безопасный ответ `500`."""
    logger.exception("studyhub.internal_error", exc_info=exc)
    content: dict[str, Any] = resolve_http_error(status.HTTP_500_INTERNAL_SERVER_ERROR)
    headers: dict[str, str] = get_rate_limit_headers(request)
    stored_request_id: Any = getattr(request.state, "request_id", None)
    request_id: str | None = stored_request_id if isinstance(stored_request_id, str) else get_request_id()

    if request_id:
        headers[REQUEST_ID_HEADER] = request_id

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=content,
        headers=headers or None,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Регистрирует централизованные обработчики ошибок в приложении FastAPI.

    Args:
        app: Экземпляр FastAPI, в который добавляются обработчики.

    Notes:
        Единый формат ответа: `{"error": {"code", "message", "details"}}`.
        Необработанные исключения не раскрывают клиенту внутренние детали.

    Examples:
        >>> register_exception_handlers(app)
    """
    app.add_exception_handler(AppError, _app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _validation_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, _http_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, _unhandled_error_handler)
