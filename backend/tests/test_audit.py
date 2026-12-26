"""
Тесты аудит-лога: структура событий, редакция ПД и интеграция с HTTP-эндпоинтами.
"""

import asyncio
import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from uuid import uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient

from app.core import (
    API_V1_PREFIX,
    AuditActorType,
    AuditEvent,
    AuditResult,
    JsonLogFormatter,
    hash_password_sync,
    log_audit,
    reset_request_id,
    set_request_id,
)
from tests.consts import TEST_DATABASE_DSN, TEST_PASSWORD


class _AuditCaptureHandler(logging.Handler):
    """Захватывает отформатированные JSON-записи логгера `studyhub.audit`."""

    def __init__(self) -> None:
        """Инициализирует пустой буфер записей."""
        super().__init__()
        self.records: list[dict[str, Any]] = []

    def emit(self, record: logging.LogRecord) -> None:
        """Форматирует запись в JSON и сохраняет словарь в буфере."""
        self.records.append(json.loads(self.format(record)))


@contextmanager
def _capture_audit() -> Iterator[list[dict[str, Any]]]:
    """Временно подключает перехватчик к логгеру `studyhub.audit`."""
    handler: _AuditCaptureHandler = _AuditCaptureHandler()
    handler.setFormatter(JsonLogFormatter())
    audit_logger: logging.Logger = logging.getLogger("studyhub.audit")
    audit_logger.addHandler(handler)

    try:
        yield handler.records
    finally:
        audit_logger.removeHandler(handler)


def _unique_email() -> str:
    """Возвращает уникальный тестовый email с префиксом `test-`."""
    return f"test-{uuid4().hex}@example.com"


def _db_execute(query: str, *args: Any) -> Any:
    """Выполняет SQL-запрос через asyncpg в отдельном event loop."""

    async def run() -> Any:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return await connection.execute(query, *args)
        finally:
            await connection.close()

    return asyncio.run(run())


def _create_admin_in_db(email: str) -> None:
    """Создаёт администратора напрямую в тестовой БД."""
    _db_execute(
        "INSERT INTO users (email, password_hash, role, full_name, has_all_branches) "
        "VALUES ($1, $2, 'admin', 'Тестовый Админ', true)",
        email,
        hash_password_sync(TEST_PASSWORD),
    )


def _login_web(client: TestClient, email: str) -> dict[str, Any]:
    """Выполняет web-вход и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    assert response.status_code == status.HTTP_200_OK, response.text

    payload: dict[str, Any] = response.json()

    return payload


def _bearer(access_token: str) -> dict[str, str]:
    """Возвращает заголовок Authorization с access-токеном."""
    return {"Authorization": f"Bearer {access_token}"}


def test_log_audit_formats_safe_json_with_request_context() -> None:
    """Проверяет поля записи аудита, редакцию чувствительных details и request_id."""
    token = set_request_id("audit-req-1")

    try:
        with _capture_audit() as records:
            log_audit(
                AuditEvent.ADMIN_USER_UPDATED,
                actor_id="actor-1",
                branch_id="branch-1",
                entity_type="user",
                entity_id="user-1",
                details={
                    "changed_fields": ["email"],
                    "email": "user@example.com",
                    "password": "topsecret",
                    "note": "phone +79001234567",
                    "safe": "ok",
                },
            )
    finally:
        reset_request_id(token)

    assert len(records) == 1
    payload: dict[str, Any] = records[0]

    assert payload["audit"] is True
    assert payload["logger"] == "studyhub.audit"
    assert payload["event"] == "admin.user_updated"
    assert payload["actor_type"] == "user"
    assert payload["actor_id"] == "actor-1"
    assert payload["branch_id"] == "branch-1"
    assert payload["entity_type"] == "user"
    assert payload["entity_id"] == "user-1"
    assert payload["result"] == "success"
    assert payload["request_id"] == "audit-req-1"
    assert payload["details"]["changed_fields"] == ["email"]
    assert payload["details"]["email"] == "[REDACTED]"
    assert payload["details"]["password"] == "[REDACTED]"
    assert payload["details"]["note"] == "phone [REDACTED]"
    assert payload["details"]["safe"] == "ok"

    serialized: str = json.dumps(payload)
    assert "topsecret" not in serialized
    assert "user@example.com" not in serialized
    assert "79001234567" not in serialized


def test_log_audit_supports_failure_and_system_actor() -> None:
    """Проверяет запись системного отказа с результатом `failure`."""
    with _capture_audit() as records:
        log_audit(
            AuditEvent.BRANCH_CLOSURE_BLOCKED,
            actor_type=AuditActorType.SYSTEM,
            result=AuditResult.FAILURE,
            entity_type="branch",
            entity_id="branch-1",
            details={"reason_code": "branch_has_active_resources"},
        )

    assert records[0]["actor_type"] == "system"
    assert records[0]["result"] == "failure"
    assert records[0]["actor_id"] is None
    assert records[0]["details"] == {"reason_code": "branch_has_active_resources"}


def test_auth_flow_writes_safe_audit_events(auth_client: TestClient) -> None:
    """Проверяет аудит регистрации, входа, выхода и отзыва устройства без токенов/ПД."""
    email: str = _unique_email()
    password: str = TEST_PASSWORD
    device_id: str = f"test-device-{uuid4().hex}"

    with _capture_audit() as records:
        register_response = auth_client.post(
            f"{API_V1_PREFIX}/auth/register",
            json={"email": email, "password": password, "full_name": "Тест Аудит"},
        )
        assert register_response.status_code == status.HTTP_201_CREATED, register_response.text
        access_token: str = _login_web(auth_client, email)["access_token"]
        logout_response = auth_client.post(f"{API_V1_PREFIX}/auth/logout", headers=_bearer(access_token))
        assert logout_response.status_code == status.HTTP_204_NO_CONTENT
        mobile_login = auth_client.post(
            f"{API_V1_PREFIX}/auth/login",
            json={"email": email, "password": password, "device_id": device_id, "platform": "android"},
        )
        assert mobile_login.status_code == status.HTTP_200_OK, mobile_login.text
        mobile_token: str = mobile_login.json()["access_token"]
        revoke_response = auth_client.delete(f"{API_V1_PREFIX}/devices/{device_id}", headers=_bearer(mobile_token))
        assert revoke_response.status_code == status.HTTP_204_NO_CONTENT

    events: list[str] = [str(record["event"]) for record in records]

    for expected in (
        AuditEvent.AUTH_REGISTER,
        AuditEvent.AUTH_LOGIN,
        AuditEvent.AUTH_LOGOUT,
        AuditEvent.AUTH_DEVICE_REVOKED,
    ):
        assert expected.value in events

    serialized: str = json.dumps(records)
    assert email not in serialized
    assert password not in serialized
    assert "Тест Аудит" not in serialized
    assert "Bearer " not in serialized

    for record in records:
        assert record["audit"] is True
        assert record["result"] == "success"
        assert record["request_id"] is not None


def test_branch_staff_and_admin_actions_write_audit_events(auth_client: TestClient) -> None:
    """Проверяет аудит действий администратора с филиалом, сотрудником и пользователями."""
    admin_email: str = _unique_email()
    _create_admin_in_db(admin_email)

    with _capture_audit() as records:
        admin_token: str = _login_web(auth_client, admin_email)["access_token"]
        admin_headers: dict[str, str] = _bearer(admin_token)
        branch_response = auth_client.post(
            f"{API_V1_PREFIX}/branches",
            json={
                "name": f"test-branch-{uuid4().hex}",
                "city": "Москва",
                "timezone": "Europe/Moscow",
                "currency": "RUB",
                "is_online": False,
                "is_public": False,
            },
            headers=admin_headers,
        )
        assert branch_response.status_code == status.HTTP_201_CREATED, branch_response.text
        branch_id: str = branch_response.json()["id"]

        patch_branch = auth_client.patch(
            f"{API_V1_PREFIX}/branches/{branch_id}",
            json={"name": f"test-branch-updated-{uuid4().hex}"},
            headers=admin_headers,
        )
        assert patch_branch.status_code == status.HTTP_200_OK, patch_branch.text

        staff_email: str = _unique_email()
        user_response = auth_client.post(
            f"{API_V1_PREFIX}/admin/users",
            json={
                "email": staff_email,
                "password": TEST_PASSWORD,
                "full_name": "Тестовый Преподаватель",
                "role": "teacher",
                "branch_id": branch_id,
                "access_level": "view",
                "is_remote": False,
            },
            headers=admin_headers,
        )
        assert user_response.status_code == status.HTTP_201_CREATED, user_response.text
        user_id: str = user_response.json()["id"]

        staff_response = auth_client.get(f"{API_V1_PREFIX}/branches/{branch_id}/staff", headers=admin_headers)
        assert staff_response.status_code == status.HTTP_200_OK, staff_response.text
        access_id: str = staff_response.json()[0]["id"]
        patch_access = auth_client.patch(
            f"{API_V1_PREFIX}/staff-access/{access_id}",
            json={"access_level": "manage", "is_remote": True},
            headers=admin_headers,
        )
        assert patch_access.status_code == status.HTTP_200_OK, patch_access.text

        patch_user = auth_client.patch(
            f"{API_V1_PREFIX}/admin/users/{user_id}",
            json={"full_name": "Обновлённое Имя"},
            headers=admin_headers,
        )
        assert patch_user.status_code == status.HTTP_200_OK, patch_user.text

        export_response = auth_client.get(f"{API_V1_PREFIX}/admin/users/{user_id}/export", headers=admin_headers)
        assert export_response.status_code == status.HTTP_200_OK, export_response.text

        anonymize_response = auth_client.post(
            f"{API_V1_PREFIX}/admin/users/{user_id}/anonymize",
            headers=admin_headers,
        )
        assert anonymize_response.status_code == status.HTTP_204_NO_CONTENT, anonymize_response.text

        close_response = auth_client.post(
            f"{API_V1_PREFIX}/branches/{branch_id}/close",
            json={"closes_at": "2030-01-01T00:00:00+00:00"},
            headers=admin_headers,
        )
        assert close_response.status_code == status.HTTP_200_OK, close_response.text
        reopen_response = auth_client.post(
            f"{API_V1_PREFIX}/branches/{branch_id}/reopen",
            headers=admin_headers,
        )
        assert reopen_response.status_code == status.HTTP_200_OK, reopen_response.text

    events: list[str] = [str(record["event"]) for record in records]

    for expected in (
        AuditEvent.BRANCH_CREATED,
        AuditEvent.BRANCH_UPDATED,
        AuditEvent.ADMIN_USER_CREATED,
        AuditEvent.STAFF_CREATED,
        AuditEvent.STAFF_ACCESS_CHANGED,
        AuditEvent.ADMIN_USER_UPDATED,
        AuditEvent.ADMIN_DATA_EXPORTED,
        AuditEvent.ADMIN_DATA_ANONYMIZED,
        AuditEvent.BRANCH_CLOSURE_SET,
        AuditEvent.BRANCH_REOPENED,
    ):
        assert expected.value in events

    serialized: str = json.dumps(records)
    assert admin_email not in serialized
    assert staff_email not in serialized
    assert TEST_PASSWORD not in serialized
    assert "Тестовый Преподаватель" not in serialized
    assert "Обновлённое Имя" not in serialized
