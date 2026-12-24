"""
Интеграционные тесты аутентификации web/mobile, ротации, reuse detection и устройств.
"""

import asyncio
from typing import Any
from uuid import uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX
from tests.consts import (
    TEST_DATABASE_DSN,
    TEST_HEADER_LIMIT,
    TEST_HEADER_REMAINING,
    TEST_HEADER_RESET,
    TEST_HEADER_RETRY_AFTER,
    TEST_NEW_PASSWORD,
    TEST_PASSWORD,
    TEST_REFRESH_COOKIE_NAME,
)


def _unique_email() -> str:
    """Возвращает уникальный тестовый email."""
    return f"test-{uuid4().hex}@example.com"


def _register_user(client: TestClient, email: str, password: str = TEST_PASSWORD) -> dict[str, Any]:
    """Регистрирует студента и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/register",
        json={"email": email, "password": password, "full_name": "Тестовый Студент"},
    )

    assert response.status_code == status.HTTP_201_CREATED
    payload: dict[str, Any] = response.json()

    return payload


def _login_web(client: TestClient, email: str, password: str = TEST_PASSWORD) -> dict[str, Any]:
    """Выполняет web-вход и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_200_OK
    payload: dict[str, Any] = response.json()

    return payload


def _login_mobile(
    client: TestClient,
    email: str,
    device_id: str,
    password: str = TEST_PASSWORD,
) -> dict[str, Any]:
    """Выполняет mobile-вход с устройством и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={
            "email": email,
            "password": password,
            "device_id": device_id,
            "platform": "android",
            "app_version": "1.0.0",
            "fcm_token": "fcm-test-token",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    payload: dict[str, Any] = response.json()

    return payload


def _auth_headers(access_token: str) -> dict[str, str]:
    """Возвращает заголовок Authorization с Bearer-токеном."""
    return {"Authorization": f"Bearer {access_token}"}


def _set_user_inactive(email: str) -> None:
    """Деактивирует пользователя напрямую в тестовой БД."""

    async def update() -> None:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            await connection.execute("UPDATE users SET is_active = false WHERE email = $1", email)
        finally:
            await connection.close()

    asyncio.run(update())


def test_register_rejects_extra_fields_and_short_password(auth_client: TestClient) -> None:
    """Проверяет строгость публичной регистрации и минимальную длину пароля."""
    email: str = _unique_email()
    extra_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/register",
        json={
            "email": email,
            "password": TEST_PASSWORD,
            "full_name": "Иван",
            "role": "admin",
        },
    )
    short_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/register",
        json={"email": email, "password": "short-password", "full_name": "Иван"},
    )

    assert extra_response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert extra_response.json()["error"]["code"] == "validation_error"
    assert short_response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert short_response.json()["error"]["code"] == "invalid_password"


def test_web_auth_chain_register_login_me_refresh_reuse_logout(auth_client: TestClient) -> None:
    """Проверяет цепочку web-аутентификации с cookie, ротацией и reuse detection."""
    email: str = _unique_email()
    registered = _register_user(auth_client, email)
    assert registered["role"] == "student"
    assert "password_hash" not in registered
    login_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    login_payload: dict[str, Any] = login_response.json()

    assert login_response.status_code == status.HTTP_200_OK
    assert login_payload["refresh_token"] is None
    assert TEST_HEADER_LIMIT in login_response.headers
    assert TEST_HEADER_REMAINING in login_response.headers
    assert TEST_HEADER_RESET in login_response.headers
    assert TEST_HEADER_RETRY_AFTER not in login_response.headers
    cookie_header: str = login_response.headers.get("set-cookie", "").lower()
    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header
    assert "path=/api/v1/auth" in cookie_header
    old_refresh: str | None = auth_client.cookies.get(TEST_REFRESH_COOKIE_NAME)
    assert old_refresh
    access_token: str = login_payload["access_token"]
    me_response = auth_client.get(
        f"{API_V1_PREFIX}/auth/me",
        headers=_auth_headers(access_token),
    )
    assert me_response.status_code == status.HTTP_200_OK
    assert me_response.json()["email"] == email

    refresh_response = auth_client.post(f"{API_V1_PREFIX}/auth/refresh")
    refresh_payload: dict[str, Any] = refresh_response.json()

    assert refresh_response.status_code == status.HTTP_200_OK
    assert refresh_payload["refresh_token"] is None
    assert refresh_payload["access_token"] != access_token
    new_refresh: str | None = auth_client.cookies.get(TEST_REFRESH_COOKIE_NAME)
    assert new_refresh
    assert new_refresh != old_refresh

    auth_client.cookies.clear()
    auth_client.cookies.set(TEST_REFRESH_COOKIE_NAME, old_refresh, path="/api/v1/auth")
    reuse_response = auth_client.post(f"{API_V1_PREFIX}/auth/refresh")

    assert reuse_response.status_code == status.HTTP_401_UNAUTHORIZED
    assert reuse_response.json()["error"]["code"] == "refresh_token_reused"

    auth_client.cookies.clear()
    auth_client.cookies.set(TEST_REFRESH_COOKIE_NAME, new_refresh, path="/api/v1/auth")
    revoked_response = auth_client.post(f"{API_V1_PREFIX}/auth/refresh")

    assert revoked_response.status_code == status.HTTP_401_UNAUTHORIZED
    assert revoked_response.json()["error"]["code"] == "invalid_token"

    new_access: str = refresh_payload["access_token"]
    logout_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/logout",
        headers=_auth_headers(new_access),
    )
    assert logout_response.status_code == status.HTTP_204_NO_CONTENT
    auth_client.cookies.clear()
    auth_client.cookies.set(TEST_REFRESH_COOKIE_NAME, new_refresh, path="/api/v1/auth")
    after_logout = auth_client.post(f"{API_V1_PREFIX}/auth/refresh")
    assert after_logout.status_code == status.HTTP_401_UNAUTHORIZED


def test_mobile_auth_chain_refresh_reuse_logout_and_devices(auth_client: TestClient) -> None:
    """Проверяет цепочку mobile-аутентификации, устройства, отзыв и logout."""
    email: str = _unique_email()
    device_id: str = f"device-{uuid4().hex}"
    _register_user(auth_client, email)
    login_payload = _login_mobile(auth_client, email, device_id)

    assert login_payload["refresh_token"] is not None
    assert auth_client.cookies.get(TEST_REFRESH_COOKIE_NAME) is None
    access_token: str = login_payload["access_token"]
    old_refresh: str = login_payload["refresh_token"]
    me_response = auth_client.get(
        f"{API_V1_PREFIX}/auth/me",
        headers=_auth_headers(access_token),
    )
    assert me_response.status_code == status.HTTP_200_OK
    devices_response = auth_client.get(
        f"{API_V1_PREFIX}/auth/devices",
        headers=_auth_headers(access_token),
    )
    devices: list[dict[str, Any]] = devices_response.json()

    assert devices_response.status_code == status.HTTP_200_OK
    assert len(devices) == 1
    assert devices[0]["device_id"] == device_id
    assert devices[0]["platform"] == "android"
    assert "fcm_token" not in devices[0]

    refresh_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": old_refresh, "device_id": device_id},
    )
    refresh_payload: dict[str, Any] = refresh_response.json()

    assert refresh_response.status_code == status.HTTP_200_OK
    assert refresh_payload["refresh_token"] is not None
    assert refresh_payload["refresh_token"] != old_refresh
    new_refresh: str = refresh_payload["refresh_token"]
    assert refresh_payload["access_token"] != access_token

    reuse_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": old_refresh, "device_id": device_id},
    )
    assert reuse_response.status_code == status.HTTP_401_UNAUTHORIZED
    assert reuse_response.json()["error"]["code"] == "refresh_token_reused"
    revoked_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": new_refresh, "device_id": device_id},
    )
    assert revoked_response.status_code == status.HTTP_401_UNAUTHORIZED

    relogin_payload = _login_mobile(auth_client, email, device_id)
    logout_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/logout",
        headers=_auth_headers(relogin_payload["access_token"]),
    )
    assert logout_response.status_code == status.HTTP_204_NO_CONTENT
    after_logout = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": relogin_payload["refresh_token"], "device_id": device_id},
    )
    assert after_logout.status_code == status.HTTP_401_UNAUTHORIZED

    device_session_payload = _login_mobile(auth_client, email, device_id)
    revoke_response = auth_client.delete(
        f"{API_V1_PREFIX}/auth/devices/{device_id}",
        headers=_auth_headers(device_session_payload["access_token"]),
    )
    assert revoke_response.status_code == status.HTTP_204_NO_CONTENT
    after_revoke = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": device_session_payload["refresh_token"], "device_id": device_id},
    )
    assert after_revoke.status_code == status.HTTP_401_UNAUTHORIZED
    empty_devices = auth_client.get(
        f"{API_V1_PREFIX}/auth/devices",
        headers=_auth_headers(device_session_payload["access_token"]),
    )
    assert empty_devices.json() == []


def test_mobile_refresh_requires_matching_device_id(auth_client: TestClient) -> None:
    """Проверяет, что mobile-refresh с чужим device_id отклоняется без отзыва семьи."""
    email: str = _unique_email()
    device_id: str = f"device-{uuid4().hex}"
    _register_user(auth_client, email)
    login_payload = _login_mobile(auth_client, email, device_id)
    mismatch = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": login_payload["refresh_token"], "device_id": "other-device"},
    )
    assert mismatch.status_code == status.HTTP_401_UNAUTHORIZED
    assert mismatch.json()["error"]["code"] == "invalid_token"
    correct = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": login_payload["refresh_token"], "device_id": device_id},
    )
    assert correct.status_code == status.HTTP_200_OK


def test_invalid_credentials_and_inactive_account_same_401(auth_client: TestClient) -> None:
    """Проверяет одинаковый ответ `401` для неверного пароля, чужого email и неактивного аккаунта."""
    email: str = _unique_email()
    _register_user(auth_client, email)
    wrong_password = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": "wrong-password-value"},
    )
    unknown_email = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": _unique_email(), "password": TEST_PASSWORD},
    )
    _set_user_inactive(email)
    inactive = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )

    assert wrong_password.status_code == status.HTTP_401_UNAUTHORIZED
    assert unknown_email.status_code == status.HTTP_401_UNAUTHORIZED
    assert inactive.status_code == status.HTTP_401_UNAUTHORIZED
    assert wrong_password.json() == unknown_email.json() == inactive.json()
    assert wrong_password.json()["error"]["code"] == "invalid_credentials"


def test_change_password_revokes_other_sessions_but_keeps_current(auth_client: TestClient) -> None:
    """Проверяет смену пароля: старые сессии отозваны, текущая и новый пароль работают."""
    email: str = _unique_email()
    device_one: str = f"device-{uuid4().hex}"
    device_two: str = f"device-{uuid4().hex}"
    _register_user(auth_client, email)
    session_one = _login_mobile(auth_client, email, device_one)
    session_two = _login_mobile(auth_client, email, device_two)
    change_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/change-password",
        headers=_auth_headers(session_two["access_token"]),
        json={"old_password": TEST_PASSWORD, "new_password": TEST_NEW_PASSWORD},
    )

    assert change_response.status_code == status.HTTP_204_NO_CONTENT
    old_login = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    new_login = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_NEW_PASSWORD},
    )
    assert old_login.status_code == status.HTTP_401_UNAUTHORIZED
    assert new_login.status_code == status.HTTP_200_OK
    revoked_session = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": session_one["refresh_token"], "device_id": device_one},
    )
    current_session = auth_client.post(
        f"{API_V1_PREFIX}/auth/refresh",
        json={"refresh_token": session_two["refresh_token"], "device_id": device_two},
    )
    assert revoked_session.status_code == status.HTTP_401_UNAUTHORIZED
    assert current_session.status_code == status.HTTP_200_OK


def test_me_requires_valid_access_token(auth_client: TestClient) -> None:
    """Проверяет `401` без токена и с невалидным access JWT."""
    missing = auth_client.get(f"{API_V1_PREFIX}/auth/me")
    invalid = auth_client.get(
        f"{API_V1_PREFIX}/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert missing.status_code == status.HTTP_401_UNAUTHORIZED
    assert missing.json()["error"]["code"] == "unauthorized"
    assert invalid.status_code == status.HTTP_401_UNAUTHORIZED
    assert invalid.json()["error"]["code"] == "invalid_token"
