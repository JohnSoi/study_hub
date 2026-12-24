"""
Тесты зависимостей аутентификации: проверка ролей через `require_auth`.
"""

from types import SimpleNamespace
from typing import cast

from fastapi import Depends, FastAPI, status
from fastapi.testclient import TestClient

from app.api import get_current_user, require_auth
from app.core import UserRole, register_exception_handlers
from app.modules.identity import User
from tests.consts import TEST_ACCESS_SCOPE


def _build_role_app(role: UserRole) -> FastAPI:
    """Создаёт тестовое приложение с эндпоинтом только для администраторов."""
    application: FastAPI = FastAPI()
    register_exception_handlers(application)
    fake_user = cast(User, SimpleNamespace(role=role.value, is_active=True))

    async def override_current_user() -> User:
        """Возвращает заранее подготовленного пользователя с заданной ролью."""
        return fake_user

    application.dependency_overrides[get_current_user] = override_current_user

    @application.get("/admin-only")
    async def admin_only(
        current_user: User = Depends(
            require_auth(TEST_ACCESS_SCOPE, roles=frozenset({UserRole.ADMIN})),
        ),
    ) -> dict[str, str]:
        return {"role": current_user.role}

    return application


def test_require_auth_rejects_wrong_role_with_403() -> None:
    """Проверяет, что пользователь с ролью студента получает `403`."""
    app: FastAPI = _build_role_app(UserRole.STUDENT)

    with TestClient(app) as client:
        response = client.get("/admin-only")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"]["code"] == "forbidden"


def test_require_auth_allows_expected_role() -> None:
    """Проверяет, что администратор проходит проверку роли."""
    app: FastAPI = _build_role_app(UserRole.ADMIN)

    with TestClient(app) as client:
        response = client.get("/admin-only")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"role": "admin"}
