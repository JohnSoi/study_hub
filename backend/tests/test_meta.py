"""
Тесты служебного эндпоинта метаданных API.
"""

from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX, settings


def test_meta_returns_api_version_and_min_app_versions(auth_client: TestClient) -> None:
    """Проверяет ответ `/api/v1/meta` с версией API и минимальными версиями приложений."""
    response = auth_client.get(f"{API_V1_PREFIX}/meta")
    payload: dict[str, object] = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert payload == {
        "api_version": "v1",
        "min_app_version": {
            "android": settings.min_app_version_android,
            "ios": settings.min_app_version_ios,
        },
    }
