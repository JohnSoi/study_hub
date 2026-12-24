"""
Интеграционные тесты служебного health-эндпоинта.
"""

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok_for_all_components() -> None:
    """
    Проверяет, что `/health` возвращает 200 и статусы `ok` всех компонентов.

    Notes:
        Тест требует запущенных PostgreSQL и Redis из dev-`docker-compose.yml`.

    Examples:
        >>> test_health_returns_ok_for_all_components()
    """
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == status.HTTP_200_OK
    payload: dict[str, str] = response.json()
    assert payload == {
        "status": "ok",
        "db": "ok",
        "redis": "ok",
        "storage": "ok",
    }
