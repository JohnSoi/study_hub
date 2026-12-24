"""
Тесты единого формата ошибок API и централизованных обработчиков.
"""

from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core import ForbiddenError, NotFoundError, register_exception_handlers, resolve_http_error


class SamplePayload(BaseModel):
    """Тело запроса для проверки ошибки валидации."""

    title: str


def _make_test_app() -> FastAPI:
    """Создаёт тестовое приложение с обработчиками ошибок ядра."""
    app: FastAPI = FastAPI()
    register_exception_handlers(app)

    @app.get("/not-found")
    async def not_found() -> None:
        raise NotFoundError("Курс не найден.")

    @app.get("/forbidden")
    async def forbidden() -> None:
        raise ForbiddenError("Нет доступа.", details={"reason": "role"})

    @app.post("/echo")
    async def echo(payload: SamplePayload) -> dict[str, str]:
        return {"title": payload.title}

    return app


def test_resolve_http_error_defaults_and_custom_details() -> None:
    """Проверяет формирование тела ошибки по статусу и словарю деталей."""
    default_payload = resolve_http_error(status.HTTP_404_NOT_FOUND)
    assert default_payload == {
        "error": {
            "code": "not_found",
            "message": "Ресурс не найден.",
            "details": {},
        }
    }

    custom_payload = resolve_http_error(
        status.HTTP_409_CONFLICT,
        {"code": "branch_closed", "message": "Филиал закрыт.", "details": {"branch_id": "1"}},
    )
    assert custom_payload["error"]["code"] == "branch_closed"
    assert custom_payload["error"]["message"] == "Филиал закрыт."
    assert custom_payload["error"]["details"] == {"branch_id": "1"}


def test_app_error_response_format() -> None:
    """Проверяет сериализацию доменного исключения в единый формат."""
    client: TestClient = TestClient(_make_test_app())

    response = client.get("/forbidden")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json() == {
        "error": {
            "code": "forbidden",
            "message": "Нет доступа.",
            "details": {"reason": "role"},
        }
    }


def test_not_found_exception_response_format() -> None:
    """Проверяет ответ `404` для доменного `NotFoundError`."""
    client: TestClient = TestClient(_make_test_app())

    response = client.get("/not-found")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "Курс не найден.",
            "details": {},
        }
    }


def test_unknown_route_returns_unified_404() -> None:
    """Проверяет единый формат для несуществующего маршрута."""
    client: TestClient = TestClient(_make_test_app())

    response = client.get("/does-not-exist")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    payload: dict[str, object] = response.json()
    assert payload["error"] == {
        "code": "not_found",
        "message": "Ресурс не найден.",
        "details": {},
    }


def test_validation_error_returns_unified_422_without_raw_input() -> None:
    """Проверяет единый формат `422` и отсутствие исходного значения в деталях."""
    client: TestClient = TestClient(_make_test_app())

    response = client.post("/echo", json={"wrong": "secret-value"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    payload: dict[str, object] = response.json()
    error: dict[str, object] = payload["error"]  # type: ignore[assignment]
    assert error["code"] == "validation_error"
    assert "secret-value" not in response.text
    details: dict[str, object] = error["details"]  # type: ignore[assignment]
    fields: list[dict[str, str]] = details["fields"]  # type: ignore[assignment]
    assert fields[0]["loc"] == "body.title"
