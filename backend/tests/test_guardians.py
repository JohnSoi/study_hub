"""
Интеграционные тесты связей «родитель/куратор — студент».
"""

import asyncio
from typing import Any
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX, hash_password_sync
from tests.consts import TEST_DATABASE_DSN, TEST_PASSWORD


def _unique_email() -> str:
    """Возвращает уникальный тестовый email."""
    return f"test-{uuid4().hex}@example.com"


def _auth_headers(token: str) -> dict[str, str]:
    """Возвращает заголовок Authorization с Bearer-токеном."""
    return {"Authorization": f"Bearer {token}"}


def _db_fetchval(query: str, *args: Any) -> Any:
    """Возвращает первое значение SQL-запроса через asyncpg."""

    async def run() -> Any:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return await connection.fetchval(query, *args)
        finally:
            await connection.close()

    return asyncio.run(run())


def _create_user_in_db(email: str, role: str, has_all_branches: bool = False) -> UUID:
    """Создаёт пользователя в тестовой БД."""
    password_hash: str = hash_password_sync(TEST_PASSWORD)
    result: UUID = _db_fetchval(
        "INSERT INTO users (email, password_hash, role, full_name, has_all_branches) "
        "VALUES ($1, $2, $3, $4, $5) RETURNING id",
        email,
        password_hash,
        role,
        f"Тестовый {role}",
        has_all_branches,
    )
    return result


def _headers_for(client: TestClient, email: str) -> dict[str, str]:
    """Логинит пользователя и возвращает заголовки авторизации."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    assert response.status_code == status.HTTP_200_OK, response.text
    return _auth_headers(response.json()["access_token"])


def test_guardian_links_request_confirm_scope_and_revoke(auth_client: TestClient) -> None:
    """Проверяет запрос, подтверждение, роли, уникальность, отзыв и повторный запрос связи."""
    parent_email: str = _unique_email()
    parent_two_email: str = _unique_email()
    student_email: str = _unique_email()
    outsider_email: str = _unique_email()
    admin_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _create_user_in_db(parent_two_email, "parent")
    student_id: UUID = _create_user_in_db(student_email, "student")
    _create_user_in_db(outsider_email, "student")
    _create_user_in_db(admin_email, "admin", True)
    parent_headers: dict[str, str] = _headers_for(auth_client, parent_email)
    parent_two_headers: dict[str, str] = _headers_for(auth_client, parent_two_email)
    student_headers: dict[str, str] = _headers_for(auth_client, student_email)
    outsider_headers: dict[str, str] = _headers_for(auth_client, outsider_email)
    admin_headers: dict[str, str] = _headers_for(auth_client, admin_email)

    empty_parent = auth_client.get(f"{API_V1_PREFIX}/guardian-links", headers=parent_headers)
    assert empty_parent.status_code == status.HTTP_200_OK
    assert empty_parent.json() == []
    forbidden_student = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": student_email},
        headers=student_headers,
    )
    assert forbidden_student.status_code == status.HTTP_403_FORBIDDEN
    invalid_payload = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": "not-an-email"},
        headers=parent_headers,
    )
    assert invalid_payload.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    missing_student = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": _unique_email()},
        headers=parent_headers,
    )
    assert missing_student.status_code == status.HTTP_404_NOT_FOUND

    created = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": student_email, "relation": "mother"},
        headers=parent_headers,
    )
    assert created.status_code == status.HTTP_201_CREATED, created.text
    link: dict[str, Any] = created.json()
    link_id: str = link["id"]
    assert link["guardian_id"] == str(parent_id)
    assert link["student_id"] == str(student_id)
    assert link["status"] == "pending"
    assert link["confirmed_at"] is None
    assert link["relation"] == "mother"
    assert link["student_full_name"] == "Тестовый student"
    duplicate = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": student_email},
        headers=parent_headers,
    )
    assert duplicate.status_code == status.HTTP_409_CONFLICT
    assert duplicate.json()["error"]["code"] == "guardian_link_exists"

    student_links = auth_client.get(f"{API_V1_PREFIX}/guardian-links", headers=student_headers)
    assert student_links.status_code == status.HTTP_200_OK
    assert [item["id"] for item in student_links.json()] == [link_id]
    other_parent_links = auth_client.get(
        f"{API_V1_PREFIX}/guardian-links",
        headers=parent_two_headers,
    )
    assert other_parent_links.status_code == status.HTTP_200_OK
    assert other_parent_links.json() == []
    outsider_confirm = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links/{link_id}/confirm",
        headers=outsider_headers,
    )
    assert outsider_confirm.status_code == status.HTTP_404_NOT_FOUND
    parent_confirm = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links/{link_id}/confirm",
        headers=parent_headers,
    )
    assert parent_confirm.status_code == status.HTTP_403_FORBIDDEN
    confirmed = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links/{link_id}/confirm",
        headers=student_headers,
    )
    assert confirmed.status_code == status.HTTP_200_OK, confirmed.text
    assert confirmed.json()["status"] == "active"
    assert confirmed.json()["confirmed_at"] is not None
    repeat_confirm = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links/{link_id}/confirm",
        headers=student_headers,
    )
    assert repeat_confirm.status_code == status.HTTP_409_CONFLICT
    assert repeat_confirm.json()["error"]["code"] == "guardian_link_not_pending"

    admin_links = auth_client.get(f"{API_V1_PREFIX}/guardian-links", headers=admin_headers)
    assert admin_links.status_code == status.HTTP_200_OK
    assert link_id in {item["id"] for item in admin_links.json()}
    other_parent_revoke = auth_client.delete(
        f"{API_V1_PREFIX}/guardian-links/{link_id}",
        headers=parent_two_headers,
    )
    assert other_parent_revoke.status_code == status.HTTP_404_NOT_FOUND
    revoked = auth_client.delete(
        f"{API_V1_PREFIX}/guardian-links/{link_id}",
        headers=parent_headers,
    )
    assert revoked.status_code == status.HTTP_204_NO_CONTENT
    repeat_revoke = auth_client.delete(
        f"{API_V1_PREFIX}/guardian-links/{link_id}",
        headers=parent_headers,
    )
    assert repeat_revoke.status_code == status.HTTP_204_NO_CONTENT
    after_revoke = auth_client.get(f"{API_V1_PREFIX}/guardian-links", headers=parent_headers)
    assert after_revoke.status_code == status.HTTP_200_OK
    assert after_revoke.json()[0]["status"] == "revoked"
    new_request = auth_client.post(
        f"{API_V1_PREFIX}/guardian-links",
        json={"student_email": student_email},
        headers=parent_headers,
    )
    assert new_request.status_code == status.HTTP_201_CREATED, new_request.text
    assert new_request.json()["status"] == "pending"
    assert new_request.json()["id"] != link_id
