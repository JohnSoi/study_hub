"""
Интеграционные тесты модуля organization: филиалы, доступы и администрирование пользователей.
"""

import asyncio
import json
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.core import API_V1_PREFIX, hash_password_sync
from app.modules.organization import process_due_branch_closures
from tests.consts import TEST_DATABASE_DSN, TEST_DATABASE_URL, TEST_PASSWORD


def _unique_email() -> str:
    """Возвращает уникальный тестовый email."""
    return f"test-{uuid4().hex}@example.com"


def _unique_branch_name() -> str:
    """Возвращает уникальное тестовое название филиала с префиксом `test-`."""
    return f"test-branch-{uuid4().hex}"


def _auth_headers(access_token: str) -> dict[str, str]:
    """Возвращает заголовок Authorization с Bearer-токеном."""
    return {"Authorization": f"Bearer {access_token}"}


def _db_execute(query: str, *args: Any) -> Any:
    """Выполняет один SQL-запрос через asyncpg в отдельном event loop."""

    async def run() -> Any:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return await connection.execute(query, *args)
        finally:
            await connection.close()

    return asyncio.run(run())


def _db_fetchval(query: str, *args: Any) -> Any:
    """Возвращает первое значение SQL-запроса через asyncpg."""

    async def run() -> Any:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return await connection.fetchval(query, *args)
        finally:
            await connection.close()

    return asyncio.run(run())


def _create_admin_in_db(email: str) -> None:
    """Создаёт администратора напрямую в тестовой БД."""
    password_hash: str = hash_password_sync(TEST_PASSWORD)
    _db_execute(
        "INSERT INTO users (email, password_hash, role, full_name, has_all_branches) "
        "VALUES ($1, $2, 'admin', 'Тестовый Админ', true)",
        email,
        password_hash,
    )


def _login_web(client: TestClient, email: str, password: str = TEST_PASSWORD) -> dict[str, Any]:
    """Выполняет web-вход и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_200_OK
    payload: dict[str, Any] = response.json()

    return payload


def _create_admin_session(client: TestClient) -> tuple[str, dict[str, str]]:
    """Создаёт администратора в БД, логинит его и возвращает email и заголовки."""
    email: str = _unique_email()
    _create_admin_in_db(email)
    payload = _login_web(client, email)

    return email, _auth_headers(payload["access_token"])


def _create_branch(
    client: TestClient,
    headers: dict[str, str],
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовый филиал через API и возвращает JSON ответа."""
    body: dict[str, Any] = {
        "name": _unique_branch_name(),
        "city": "Москва",
        "address": "ул. Тестовая, 1",
        "timezone": "Europe/Moscow",
        "currency": "RUB",
        "is_online": False,
        "is_public": False,
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/branches", json=body, headers=headers)

    assert response.status_code == status.HTTP_201_CREATED, response.text
    payload: dict[str, Any] = response.json()

    return payload


def _insert_group_with_teacher(
    branch_id: str,
    *,
    group_status: str = "active",
    teacher_id: str | None = None,
) -> tuple[UUID, UUID | None]:
    """Создаёт тестовый курс, группу и опциональное назначение преподавателя."""

    async def create() -> tuple[UUID, UUID | None]:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            course_id: UUID = await connection.fetchval(
                "INSERT INTO courses (slug, title, status, delivery, created_via) "
                "VALUES ($1, 'Тестовый курс', 'draft', 'offline', 'web') RETURNING id",
                f"test-{uuid4().hex}",
            )
            group_id: UUID = await connection.fetchval(
                "INSERT INTO groups (course_id, branch_id, title, status, start_date, capacity, "
                "rate_coefficient, is_public) "
                "VALUES ($1, $2, $3, $4, CURRENT_DATE, 10, 1.00, false) RETURNING id",
                course_id,
                UUID(branch_id),
                f"test-group-{uuid4().hex}",
                group_status,
            )
            assignment_id: UUID | None = None

            if teacher_id is not None:
                assignment_id = await connection.fetchval(
                    "INSERT INTO group_teachers (group_id, teacher_id, is_primary) VALUES ($1, $2, true) RETURNING id",
                    group_id,
                    UUID(teacher_id),
                )

            return group_id, assignment_id
        finally:
            await connection.close()

    return asyncio.run(create())


def _delete_group(group_id: UUID) -> None:
    """Удаляет тестовую группу (каскадно удаляя назначения преподавателей)."""
    _db_execute("DELETE FROM groups WHERE id = $1", group_id)


def _set_closes_at(branch_id: str, closes_at: datetime) -> None:
    """Устанавливает дату закрытия филиала напрямую в БД."""
    _db_execute("UPDATE branches SET closes_at = $2 WHERE id = $1", UUID(branch_id), closes_at)


def _fetch_outbox_events(branch_id: str) -> list[dict[str, Any]]:
    """Читает outbox-события, связанные с филиалом."""

    async def fetch() -> list[dict[str, Any]]:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            rows = await connection.fetch(
                "SELECT event_type, payload FROM outbox_events WHERE payload->>'branch_id' = $1",
                branch_id,
            )
        finally:
            await connection.close()

        events: list[dict[str, Any]] = []

        for row in rows:
            raw_payload: Any = row["payload"]
            parsed_payload: dict[str, Any] = (
                json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
            )
            events.append({"event_type": row["event_type"], "payload": parsed_payload})

        return events

    return asyncio.run(fetch())


def _process_due_closures() -> int:
    """Запускает обработчик наступивших закрытий с отдельным движком БД."""

    async def run() -> int:
        engine: AsyncEngine = create_async_engine(TEST_DATABASE_URL)
        session_factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)

        try:
            async with session_factory() as session:
                return await process_due_branch_closures(session)
        finally:
            await engine.dispose()

    return asyncio.run(run())


def test_branch_crud_and_validation(auth_client: TestClient) -> None:
    """Проверяет CRUD филиала, валидацию и запрет создания для не-администратора."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    created = _create_branch(
        auth_client,
        admin_headers,
        name=_unique_branch_name(),
        currency="rub",
        city="  Казань  ",
    )

    assert created["currency"] == "RUB"
    assert created["city"] == "Казань"
    assert created["is_closed"] is False
    branch_id: str = created["id"]
    list_response = auth_client.get(f"{API_V1_PREFIX}/branches", headers=admin_headers)
    assert list_response.status_code == status.HTTP_200_OK
    assert branch_id in {item["id"] for item in list_response.json()}
    patch_response = auth_client.patch(
        f"{API_V1_PREFIX}/branches/{branch_id}",
        json={"name": "test-updated-branch", "is_public": True},
        headers=admin_headers,
    )
    assert patch_response.status_code == status.HTTP_200_OK
    assert patch_response.json()["name"] == "test-updated-branch"
    assert patch_response.json()["is_public"] is True

    bad_timezone = auth_client.post(
        f"{API_V1_PREFIX}/branches",
        json={
            "name": _unique_branch_name(),
            "city": "Москва",
            "timezone": "Invalid/Zone",
            "currency": "RUB",
        },
        headers=admin_headers,
    )
    missing_city = auth_client.post(
        f"{API_V1_PREFIX}/branches",
        json={
            "name": _unique_branch_name(),
            "timezone": "Europe/Moscow",
            "currency": "RUB",
            "is_online": False,
        },
        headers=admin_headers,
    )
    assert bad_timezone.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert bad_timezone.json()["error"]["code"] == "invalid_timezone"
    assert missing_city.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert missing_city.json()["error"]["code"] == "branch_city_required"

    student_email: str = _unique_email()
    auth_client.post(
        f"{API_V1_PREFIX}/auth/register",
        json={"email": student_email, "password": TEST_PASSWORD, "full_name": "Студент"},
    )
    student_headers = _auth_headers(_login_web(auth_client, student_email)["access_token"])
    forbidden = auth_client.post(
        f"{API_V1_PREFIX}/branches",
        json={
            "name": _unique_branch_name(),
            "city": "Москва",
            "timezone": "Europe/Moscow",
            "currency": "RUB",
        },
        headers=student_headers,
    )
    assert forbidden.status_code == status.HTTP_403_FORBIDDEN


def test_director_branch_visibility_and_permissions(auth_client: TestClient) -> None:
    """Проверяет, что директор видит и меняет только свой филиал и не создаёт admin."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    branch_a = _create_branch(auth_client, admin_headers)
    branch_b = _create_branch(auth_client, admin_headers)
    director_email: str = _unique_email()
    create_director = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": director_email,
            "password": TEST_PASSWORD,
            "full_name": "Директор Филиала",
            "role": "director",
            "branch_id": branch_a["id"],
        },
        headers=admin_headers,
    )
    assert create_director.status_code == status.HTTP_201_CREATED
    director_headers = _auth_headers(_login_web(auth_client, director_email)["access_token"])
    visible = auth_client.get(f"{API_V1_PREFIX}/branches", headers=director_headers)

    assert visible.status_code == status.HTTP_200_OK
    assert [item["id"] for item in visible.json()] == [branch_a["id"]]
    foreign_get = auth_client.get(f"{API_V1_PREFIX}/branches/{branch_b['id']}", headers=director_headers)
    foreign_patch = auth_client.patch(
        f"{API_V1_PREFIX}/branches/{branch_b['id']}",
        json={"name": "test-hack"},
        headers=director_headers,
    )
    create_branch = auth_client.post(
        f"{API_V1_PREFIX}/branches",
        json={
            "name": _unique_branch_name(),
            "city": "Москва",
            "timezone": "Europe/Moscow",
            "currency": "RUB",
        },
        headers=director_headers,
    )
    assert foreign_get.status_code == status.HTTP_404_NOT_FOUND
    assert foreign_patch.status_code == status.HTTP_404_NOT_FOUND
    assert create_branch.status_code == status.HTTP_403_FORBIDDEN

    create_admin = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": _unique_email(),
            "password": TEST_PASSWORD,
            "full_name": "Новый Админ",
            "role": "admin",
            "branch_id": branch_a["id"],
        },
        headers=director_headers,
    )
    create_foreign_teacher = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": _unique_email(),
            "password": TEST_PASSWORD,
            "full_name": "Чужой Учитель",
            "role": "teacher",
            "branch_id": branch_b["id"],
        },
        headers=director_headers,
    )
    assert create_admin.status_code == status.HTTP_403_FORBIDDEN
    assert create_foreign_teacher.status_code == status.HTTP_404_NOT_FOUND

    teacher_email: str = _unique_email()
    create_teacher = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": teacher_email,
            "password": TEST_PASSWORD,
            "full_name": "Свой Учитель",
            "role": "teacher",
        },
        headers=director_headers,
    )
    assert create_teacher.status_code == status.HTTP_201_CREATED
    users_response = auth_client.get(f"{API_V1_PREFIX}/admin/users", headers=director_headers)
    assert users_response.status_code == status.HTTP_200_OK
    listed_emails: set[str] = {item["email"] for item in users_response.json()["items"]}
    assert teacher_email in listed_emails
    assert director_email in listed_emails
    assert _admin_email not in listed_emails
    foreign_users = auth_client.get(
        f"{API_V1_PREFIX}/admin/users",
        params={"branch_id": branch_b["id"]},
        headers=director_headers,
    )
    assert foreign_users.status_code == status.HTTP_404_NOT_FOUND


def test_branch_close_blocked_by_groups_and_teachers(auth_client: TestClient) -> None:
    """Проверяет `409 branch_has_active_resources` при группах и преподавателях."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    branch_groups = _create_branch(auth_client, admin_headers)
    group_id, _assignment = _insert_group_with_teacher(branch_groups["id"], group_status="active")
    close_blocked = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_groups['id']}/close",
        json={"closes_at": (datetime.now(UTC) + timedelta(days=1)).isoformat()},
        headers=admin_headers,
    )

    assert close_blocked.status_code == status.HTTP_409_CONFLICT
    blocked_error: dict[str, Any] = close_blocked.json()["error"]
    assert blocked_error["code"] == "branch_has_active_resources"
    assert len(blocked_error["details"]["groups"]) == 1
    assert blocked_error["details"]["groups"][0]["id"] == str(group_id)
    assert blocked_error["details"]["teachers"] == []

    teacher_email: str = _unique_email()
    teacher_response = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": teacher_email,
            "password": TEST_PASSWORD,
            "full_name": "Учитель",
            "role": "teacher",
        },
        headers=admin_headers,
    )
    teacher_id: str = teacher_response.json()["id"]
    branch_teachers = _create_branch(auth_client, admin_headers)
    _teacher_group, _teacher_assignment = _insert_group_with_teacher(
        branch_teachers["id"],
        group_status="cancelled",
        teacher_id=teacher_id,
    )
    close_teachers_blocked = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_teachers['id']}/close",
        json={"closes_at": (datetime.now(UTC) + timedelta(days=1)).isoformat()},
        headers=admin_headers,
    )
    assert close_teachers_blocked.status_code == status.HTTP_409_CONFLICT
    teacher_details: dict[str, Any] = close_teachers_blocked.json()["error"]["details"]
    assert teacher_details["groups"] == []
    assert len(teacher_details["teachers"]) == 1
    assert teacher_details["teachers"][0]["teacher_id"] == teacher_id

    _delete_group(group_id)
    closes_at: datetime = datetime.now(UTC) + timedelta(days=2)
    close_ok = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_groups['id']}/close",
        json={"closes_at": closes_at.isoformat()},
        headers=admin_headers,
    )
    assert close_ok.status_code == status.HTTP_200_OK
    assert close_ok.json()["closes_at"] is not None
    assert close_ok.json()["is_closed"] is False
    reopen = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_groups['id']}/reopen",
        headers=admin_headers,
    )
    assert reopen.status_code == status.HTTP_200_OK
    assert reopen.json()["closes_at"] is None


def test_due_branch_closures_apply_or_block_with_outbox_event(auth_client: TestClient) -> None:
    """Проверяет повторную проверку в момент `closes_at` и событие `branch.closing_blocked`."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    branch_closed = _create_branch(auth_client, admin_headers)
    branch_blocked = _create_branch(auth_client, admin_headers)
    past_time: datetime = datetime.now(UTC) - timedelta(minutes=1)
    _set_closes_at(branch_closed["id"], past_time)
    _set_closes_at(branch_blocked["id"], past_time)
    group_id, _assignment = _insert_group_with_teacher(branch_blocked["id"], group_status="recruiting")
    processed: int = _process_due_closures()

    assert processed >= 2
    closed_state = auth_client.get(
        f"{API_V1_PREFIX}/branches/{branch_closed['id']}",
        headers=admin_headers,
    )
    assert closed_state.status_code == status.HTTP_200_OK
    assert closed_state.json()["closes_at"] is not None
    assert closed_state.json()["is_closed"] is True
    blocked_state = auth_client.get(
        f"{API_V1_PREFIX}/branches/{branch_blocked['id']}",
        headers=admin_headers,
    )
    assert blocked_state.json()["closes_at"] is None
    assert blocked_state.json()["is_closed"] is False
    events: list[dict[str, Any]] = _fetch_outbox_events(branch_blocked["id"])
    assert len(events) == 1
    assert events[0]["event_type"] == "branch.closing_blocked"
    assert events[0]["payload"]["branch_id"] == branch_blocked["id"]
    assert events[0]["payload"]["groups_count"] == 1
    assert "email" not in events[0]["payload"]
    assert _fetch_outbox_events(branch_closed["id"]) == []

    public_patch = auth_client.patch(
        f"{API_V1_PREFIX}/branches/{branch_closed['id']}",
        json={"is_public": True},
        headers=admin_headers,
    )
    assert public_patch.status_code == status.HTTP_409_CONFLICT
    assert public_patch.json()["error"]["code"] == "branch_closed"
    _delete_group(group_id)


def test_branch_features_and_staff_access(auth_client: TestClient) -> None:
    """Проверяет feature-флаги, назначение сотрудника и обновление доступа."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    feature_response = auth_client.put(
        f"{API_V1_PREFIX}/branches/{branch['id']}/features/telegram_enabled",
        json={"enabled": True},
        headers=admin_headers,
    )

    assert feature_response.status_code == status.HTTP_200_OK
    assert feature_response.json() == {"feature_key": "telegram_enabled", "enabled": True}
    features = auth_client.get(
        f"{API_V1_PREFIX}/branches/{branch['id']}/features",
        headers=admin_headers,
    )
    assert features.status_code == status.HTTP_200_OK
    assert features.json() == [{"feature_key": "telegram_enabled", "enabled": True}]
    invalid_feature = auth_client.put(
        f"{API_V1_PREFIX}/branches/{branch['id']}/features/Bad-Key",
        json={"enabled": True},
        headers=admin_headers,
    )
    assert invalid_feature.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    teacher_email: str = _unique_email()
    teacher_response = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": teacher_email,
            "password": TEST_PASSWORD,
            "full_name": "Сотрудник Филиала",
            "role": "teacher",
        },
        headers=admin_headers,
    )
    teacher_id: str = teacher_response.json()["id"]
    assign_response = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch['id']}/staff",
        json={"user_id": teacher_id, "access_level": "view", "is_remote": True},
        headers=admin_headers,
    )

    assert assign_response.status_code == status.HTTP_201_CREATED
    assigned: dict[str, Any] = assign_response.json()
    assert assigned["role"] == "teacher"
    assert assigned["access_level"] == "view"
    assert assigned["is_remote"] is True
    duplicate = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch['id']}/staff",
        json={"user_id": teacher_id, "access_level": "manage"},
        headers=admin_headers,
    )
    assert duplicate.status_code == status.HTTP_409_CONFLICT
    assert duplicate.json()["error"]["code"] == "staff_already_assigned"
    staff_list = auth_client.get(
        f"{API_V1_PREFIX}/branches/{branch['id']}/staff",
        headers=admin_headers,
    )
    assert staff_list.status_code == status.HTTP_200_OK
    assert [item["user_id"] for item in staff_list.json()] == [teacher_id]
    patch_access = auth_client.patch(
        f"{API_V1_PREFIX}/staff-access/{assigned['id']}",
        json={"access_level": "manage", "is_remote": False},
        headers=admin_headers,
    )
    assert patch_access.status_code == status.HTTP_200_OK
    assert patch_access.json()["access_level"] == "manage"
    assert patch_access.json()["is_remote"] is False


def test_admin_user_export_and_anonymize(auth_client: TestClient) -> None:
    """Проверяет экспорт и обезличивание пользователя без потери истории."""
    _admin_email, admin_headers = _create_admin_session(auth_client)
    admin_id: str = auth_client.get(f"{API_V1_PREFIX}/auth/me", headers=admin_headers).json()["id"]
    teacher_email: str = _unique_email()
    teacher_response = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": teacher_email,
            "password": TEST_PASSWORD,
            "full_name": "Экспортируемый Учитель",
            "role": "teacher",
        },
        headers=admin_headers,
    )
    teacher_id: str = teacher_response.json()["id"]
    device_id: str = f"device-{uuid4().hex}"
    login_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={
            "email": teacher_email,
            "password": TEST_PASSWORD,
            "device_id": device_id,
            "platform": "android",
            "fcm_token": "secret-fcm-token",
        },
    )
    assert login_response.status_code == status.HTTP_200_OK
    export_response = auth_client.get(
        f"{API_V1_PREFIX}/admin/users/{teacher_id}/export",
        headers=admin_headers,
    )

    assert export_response.status_code == status.HTTP_200_OK
    exported: dict[str, Any] = export_response.json()
    assert exported["user"]["email"] == teacher_email
    assert len(exported["devices"]) == 1
    assert exported["devices"][0]["device_id"] == device_id
    assert "fcm_token" not in exported["devices"][0]
    assert "password_hash" not in exported["user"]
    anonymize_response = auth_client.post(
        f"{API_V1_PREFIX}/admin/users/{teacher_id}/anonymize",
        headers=admin_headers,
    )
    assert anonymize_response.status_code == status.HTTP_204_NO_CONTENT
    anonymized_email: str = _db_fetchval("SELECT email FROM users WHERE id = $1", UUID(teacher_id))
    anonymized_name: str = _db_fetchval("SELECT full_name FROM users WHERE id = $1", UUID(teacher_id))
    anonymized_active: bool = _db_fetchval("SELECT is_active FROM users WHERE id = $1", UUID(teacher_id))
    anonymized_device_id: str = _db_fetchval(
        "SELECT device_id FROM user_devices WHERE user_id = $1",
        UUID(teacher_id),
    )
    anonymized_fcm: str | None = _db_fetchval(
        "SELECT fcm_token FROM user_devices WHERE user_id = $1",
        UUID(teacher_id),
    )
    assert str(anonymized_email).startswith("anonymized-")
    assert anonymized_name == "Анонимизированный пользователь"
    assert anonymized_active is False
    assert str(anonymized_device_id).startswith("anon-")
    assert anonymized_fcm is None
    login_after = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": teacher_email, "password": TEST_PASSWORD},
    )
    assert login_after.status_code == status.HTTP_401_UNAUTHORIZED
    anonymize_last_admin = auth_client.post(
        f"{API_V1_PREFIX}/admin/users/{admin_id}/anonymize",
        headers=admin_headers,
    )
    assert anonymize_last_admin.status_code == status.HTTP_409_CONFLICT
    assert anonymize_last_admin.json()["error"]["code"] == "last_admin_protected"


def test_admin_users_and_last_admin_protection(auth_client: TestClient) -> None:
    """Проверяет управление пользователями и защиту последнего администратора."""
    admin_email: str = _unique_email()
    _create_admin_in_db(admin_email)
    admin_payload = _login_web(auth_client, admin_email)
    admin_headers = _auth_headers(admin_payload["access_token"])
    admin_id: str = auth_client.get(f"{API_V1_PREFIX}/auth/me", headers=admin_headers).json()["id"]
    deactivate_last = auth_client.patch(
        f"{API_V1_PREFIX}/admin/users/{admin_id}",
        json={"is_active": False},
        headers=admin_headers,
    )
    demote_last = auth_client.patch(
        f"{API_V1_PREFIX}/admin/users/{admin_id}",
        json={"role": "student"},
        headers=admin_headers,
    )

    assert deactivate_last.status_code == status.HTTP_409_CONFLICT
    assert deactivate_last.json()["error"]["code"] == "last_admin_protected"
    assert demote_last.status_code == status.HTTP_409_CONFLICT
    assert demote_last.json()["error"]["code"] == "last_admin_protected"

    second_admin_email: str = _unique_email()
    create_second = auth_client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": second_admin_email,
            "password": TEST_PASSWORD,
            "full_name": "Второй Админ",
            "role": "admin",
        },
        headers=admin_headers,
    )
    assert create_second.status_code == status.HTTP_201_CREATED
    assert create_second.json()["has_all_branches"] is True
    deactivate_first = auth_client.patch(
        f"{API_V1_PREFIX}/admin/users/{admin_id}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert deactivate_first.status_code == status.HTTP_200_OK
    assert deactivate_first.json()["is_active"] is False
    inactive_login = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": admin_email, "password": TEST_PASSWORD},
    )
    assert inactive_login.status_code == status.HTTP_401_UNAUTHORIZED
    second_headers = _auth_headers(_login_web(auth_client, second_admin_email)["access_token"])
    users_list = auth_client.get(
        f"{API_V1_PREFIX}/admin/users",
        params={"search": second_admin_email},
        headers=second_headers,
    )
    assert users_list.status_code == status.HTTP_200_OK
    assert users_list.json()["total"] == 1
    assert users_list.json()["items"][0]["email"] == second_admin_email
