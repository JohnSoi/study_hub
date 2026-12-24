"""
Интеграционные тесты модуля groups: группы, расписание, зачисление и переводы.
"""

import asyncio
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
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


def _unique_branch_name() -> str:
    """Возвращает уникальное название тестового филиала."""
    return f"test-branch-{uuid4().hex}"


def _unique_slug() -> str:
    """Возвращает уникальный slug курса."""
    return f"test-course-{uuid4().hex[:12]}"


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


def _db_execute(query: str, *args: Any) -> Any:
    """Выполняет SQL-запрос через asyncpg."""

    async def run() -> Any:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return await connection.execute(query, *args)
        finally:
            await connection.close()

    return asyncio.run(run())


def _create_user_in_db(email: str, role: str, has_all_branches: bool = False) -> UUID:
    """Создаёт пользователя в тестовой БД."""
    password_hash: str = hash_password_sync(TEST_PASSWORD)
    result: UUID = _db_fetchval(
        "INSERT INTO users (email, password_hash, role, full_name, has_all_branches) "
        "VALUES ($1, $2, $3, 'Тестовый Пользователь', $4) RETURNING id",
        email,
        password_hash,
        role,
        has_all_branches,
    )
    return result


def _login(client: TestClient, email: str) -> dict[str, Any]:
    """Выполняет web-вход и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    assert response.status_code == status.HTTP_200_OK, response.text
    payload: dict[str, Any] = response.json()
    return payload


def _admin_headers(client: TestClient) -> dict[str, str]:
    """Создаёт администратора, логинит и возвращает заголовки."""
    email: str = _unique_email()
    _create_user_in_db(email, "admin", True)
    return _auth_headers(_login(client, email)["access_token"])


def _create_branch(client: TestClient, headers: dict[str, str], **overrides: Any) -> dict[str, Any]:
    """Создаёт тестовый публичный филиал."""
    body: dict[str, Any] = {
        "name": _unique_branch_name(),
        "city": "Москва",
        "timezone": "Europe/Moscow",
        "currency": "RUB",
        "is_online": False,
        "is_public": True,
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/branches", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    payload: dict[str, Any] = response.json()
    return payload


def _create_course(
    client: TestClient,
    headers: dict[str, str],
    *,
    with_plan: bool = True,
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовый курс и при необходимости тему плана."""
    body: dict[str, Any] = {
        "title": f"Test Course {uuid4().hex[:8]}",
        "slug": _unique_slug(),
        "status": "published",
        "is_public": True,
        "delivery": "offline",
        "lesson_duration_minutes": 60,
        "allowed_start_times": ["09:00", "18:00"],
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/courses", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    course: dict[str, Any] = response.json()

    if with_plan:
        plan = client.post(
            f"{API_V1_PREFIX}/courses/{course['id']}/plan-items",
            json={"title": "Topic 1"},
            headers=headers,
        )
        assert plan.status_code == status.HTTP_201_CREATED, plan.text

    return course


def _create_group(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовую группу в статусе draft."""
    body: dict[str, Any] = {
        "course_id": course_id,
        "branch_id": branch_id,
        "title": f"test-group-{uuid4().hex[:8]}",
        "start_date": (date.today() + timedelta(days=30)).isoformat(),
        "capacity": 5,
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/groups", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    group: dict[str, Any] = response.json()
    return group


def _change_status(
    client: TestClient,
    headers: dict[str, str],
    group_id: str,
    target: str,
    reason: str | None = None,
) -> Any:
    """Меняет статус группы через API."""
    body: dict[str, Any] = {"status": target}

    if reason is not None:
        body["reason"] = reason

    return client.post(f"{API_V1_PREFIX}/groups/{group_id}/status", json=body, headers=headers)


def _create_staff_via_api(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    role: str,
    branch_id: str | None = None,
    access_level: str = "manage",
) -> tuple[UUID, str]:
    """Создаёт сотрудника через `/admin/users` и возвращает его UUID и email."""
    email: str = _unique_email()
    body: dict[str, Any] = {
        "email": email,
        "password": TEST_PASSWORD,
        "full_name": f"Сотрудник {role}",
        "role": role,
        "access_level": access_level,
    }

    if branch_id is not None:
        body["branch_id"] = branch_id

    response = client.post(f"{API_V1_PREFIX}/admin/users", json=body, headers=admin_headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    return UUID(response.json()["id"]), email


def _set_slots(
    client: TestClient,
    headers: dict[str, str],
    group_id: str,
    slots: list[dict[str, Any]],
) -> Any:
    """Заменяет шаблон расписания группы."""
    return client.put(
        f"{API_V1_PREFIX}/groups/{group_id}/schedule-slots",
        json={"slots": slots},
        headers=headers,
    )


def test_group_lifecycle_slots_teachers_and_visibility(auth_client: TestClient) -> None:
    """Проверяет создание группы, расписание, требования перехода и видимость по ролям."""
    admin_headers = _admin_headers(auth_client)
    branch_a = _create_branch(auth_client, admin_headers)
    branch_b = _create_branch(auth_client, admin_headers)
    course = _create_course(auth_client, admin_headers)
    group = _create_group(auth_client, admin_headers, course["id"], branch_a["id"], capacity=2)
    group_id: str = group["id"]

    assert group["status"] == "draft"
    bad_time = _set_slots(
        auth_client,
        admin_headers,
        group_id,
        [{"weekday": 1, "starts_local_time": "10:15", "format": "offline"}],
    )
    assert bad_time.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert bad_time.json()["error"]["code"] == "start_time_not_allowed"
    slots_response = _set_slots(
        auth_client,
        admin_headers,
        group_id,
        [{"weekday": 1, "starts_local_time": "18:00", "format": "offline", "location": "101"}],
    )
    assert slots_response.status_code == status.HTTP_200_OK
    assert slots_response.json()[0]["starts_local_time"] == "18:00"
    assert slots_response.json()[0]["duration_minutes"] == 60
    recruiting = _change_status(auth_client, admin_headers, group_id, "recruiting")
    assert recruiting.status_code == status.HTTP_200_OK
    public_on_recruiting = auth_client.patch(
        f"{API_V1_PREFIX}/groups/{group_id}",
        json={"is_public": True},
        headers=admin_headers,
    )
    assert public_on_recruiting.status_code == status.HTTP_200_OK
    assert public_on_recruiting.json()["is_public"] is True
    active_without_teacher = _change_status(auth_client, admin_headers, group_id, "active")
    assert active_without_teacher.status_code == status.HTTP_409_CONFLICT
    assert active_without_teacher.json()["error"]["code"] == "group_teacher_required"

    teacher_email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(teacher_email, "teacher")
    no_access_assign = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=admin_headers,
    )
    assert no_access_assign.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert no_access_assign.json()["error"]["code"] == "teacher_branch_access_required"
    staff_response = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_a['id']}/staff",
        json={"user_id": str(teacher_id), "access_level": "view"},
        headers=admin_headers,
    )
    assert staff_response.status_code == status.HTTP_201_CREATED
    assign_response = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=admin_headers,
    )
    assert assign_response.status_code == status.HTTP_201_CREATED
    assert assign_response.json()["is_primary"] is True
    active_response = _change_status(auth_client, admin_headers, group_id, "active")
    assert active_response.status_code == status.HTTP_200_OK
    assert active_response.json()["status"] == "active"
    assert active_response.json()["is_public"] is False
    assert active_response.json()["plan_version"] == 1
    invalid_transition = _change_status(auth_client, admin_headers, group_id, "recruiting")
    assert invalid_transition.status_code == status.HTTP_409_CONFLICT
    assert invalid_transition.json()["error"]["code"] == "invalid_status_transition"
    coefficient = auth_client.patch(
        f"{API_V1_PREFIX}/groups/{group_id}/rate-coefficient",
        json={"rate_coefficient": "0.70"},
        headers=admin_headers,
    )
    assert coefficient.status_code == status.HTTP_200_OK
    assert Decimal(str(coefficient.json()["rate_coefficient"])) == Decimal("0.70")
    finished = _change_status(auth_client, admin_headers, group_id, "finished")
    assert finished.status_code == status.HTTP_200_OK
    unassign = auth_client.delete(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers/{teacher_id}",
        headers=admin_headers,
    )
    assert unassign.status_code == status.HTTP_204_NO_CONTENT
    teacher_headers = _auth_headers(_login(auth_client, teacher_email)["access_token"])
    teacher_view = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}", headers=teacher_headers)
    assert teacher_view.status_code == status.HTTP_404_NOT_FOUND

    head_a_id, head_a_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch_a["id"],
    )
    head_b_id, _head_b_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch_b["id"],
    )
    group_a = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_a["id"],
        academic_head_id=str(head_a_id),
    )
    group_b = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_b["id"],
        academic_head_id=str(head_b_id),
    )
    head_a_headers = _auth_headers(_login(auth_client, head_a_email)["access_token"])
    head_a_list = auth_client.get(f"{API_V1_PREFIX}/groups", headers=head_a_headers)
    assert head_a_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in head_a_list.json()] == [group_a["id"]]
    foreign_group = auth_client.get(
        f"{API_V1_PREFIX}/groups/{group_b['id']}",
        headers=head_a_headers,
    )
    foreign_patch = auth_client.patch(
        f"{API_V1_PREFIX}/groups/{group_b['id']}",
        json={"title": "test-hack"},
        headers=head_a_headers,
    )
    assert foreign_group.status_code == status.HTTP_404_NOT_FOUND
    assert foreign_patch.status_code == status.HTTP_404_NOT_FOUND
    own_update = auth_client.patch(
        f"{API_V1_PREFIX}/groups/{group_a['id']}",
        json={"capacity": 10},
        headers=head_a_headers,
    )
    assert own_update.status_code == status.HTTP_200_OK
    assert own_update.json()["capacity"] == 10
    head_cannot_assign = auth_client.put(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/academic-head",
        json={"academic_head_id": str(head_b_id)},
        headers=head_a_headers,
    )
    assert head_cannot_assign.status_code == status.HTTP_403_FORBIDDEN

    draft_branch = _create_branch(auth_client, admin_headers)
    closed_group = _create_group(auth_client, admin_headers, course["id"], draft_branch["id"])
    close_branch = auth_client.post(
        f"{API_V1_PREFIX}/branches/{draft_branch['id']}/close",
        json={"closes_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat()},
        headers=admin_headers,
    )
    assert close_branch.status_code == status.HTTP_200_OK
    closed_assign = auth_client.post(
        f"{API_V1_PREFIX}/groups/{closed_group['id']}/teachers",
        json={"teacher_id": str(teacher_id)},
        headers=admin_headers,
    )
    assert closed_assign.status_code == status.HTTP_409_CONFLICT
    assert closed_assign.json()["error"]["code"] == "branch_closed"


def test_enrollment_capacity_branches_and_transfer(auth_client: TestClient) -> None:
    """Проверяет вместимость, один филиал, перевод с историей и исключение."""
    admin_headers = _admin_headers(auth_client)
    branch_a = _create_branch(auth_client, admin_headers)
    branch_b = _create_branch(auth_client, admin_headers)
    course = _create_course(auth_client, admin_headers)
    group_a = _create_group(auth_client, admin_headers, course["id"], branch_a["id"], capacity=1)
    group_b = _create_group(auth_client, admin_headers, course["id"], branch_b["id"], capacity=2)

    for group_item in (group_a, group_b):
        assert _change_status(auth_client, admin_headers, group_item["id"], "recruiting").status_code == 200

    student_one: UUID = _create_user_in_db(_unique_email(), "student")
    student_two: UUID = _create_user_in_db(_unique_email(), "student")
    enroll_one = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/students",
        json={"student_id": str(student_one)},
        headers=admin_headers,
    )
    assert enroll_one.status_code == status.HTTP_201_CREATED
    assert enroll_one.json()["status"] == "active"
    full = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/students",
        json={"student_id": str(student_two)},
        headers=admin_headers,
    )
    assert full.status_code == status.HTTP_409_CONFLICT
    assert full.json()["error"]["code"] == "group_full"
    other_branch = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students",
        json={"student_id": str(student_one)},
        headers=admin_headers,
    )
    assert other_branch.status_code == status.HTTP_409_CONFLICT
    assert other_branch.json()["error"]["code"] == "student_other_branch"
    subscription_id: UUID = _db_fetchval(
        "INSERT INTO subscriptions (student_id, course_id, lessons_total, lessons_used, status) "
        "VALUES ($1, $2, 8, 0, 'active') RETURNING id",
        student_one,
        UUID(course["id"]),
    )
    transfer = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/students/{student_one}/transfer",
        json={"target_group_id": group_b["id"]},
        headers=admin_headers,
    )
    assert transfer.status_code == status.HTTP_200_OK, transfer.text
    assert transfer.json()["group_id"] == group_b["id"]
    assert transfer.json()["status"] == "active"
    source_students = auth_client.get(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/students",
        headers=admin_headers,
    ).json()
    assert source_students[0]["status"] == "transferred"
    assert source_students[0]["left_at"] is not None
    target_students = auth_client.get(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students",
        headers=admin_headers,
    ).json()
    assert target_students[0]["student_id"] == str(student_one)
    assert target_students[0]["status"] == "active"
    subscription_exists: bool = _db_fetchval(
        "SELECT EXISTS(SELECT 1 FROM subscriptions WHERE id = $1 AND student_id = $2)",
        subscription_id,
        student_one,
    )
    assert subscription_exists is True
    drop = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students/{student_one}/drop",
        headers=admin_headers,
    )
    assert drop.status_code == status.HTTP_200_OK
    assert drop.json()["status"] == "dropped"
    assert drop.json()["left_at"] is not None
    enroll_after_drop = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students",
        json={"student_id": str(student_one)},
        headers=admin_headers,
    )
    assert enroll_after_drop.status_code == status.HTTP_201_CREATED

    course_other = _create_course(auth_client, admin_headers)
    group_other_course = _create_group(
        auth_client,
        admin_headers,
        course_other["id"],
        branch_a["id"],
        capacity=2,
    )
    enroll_student_two = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students",
        json={"student_id": str(student_two)},
        headers=admin_headers,
    )
    assert enroll_student_two.status_code == status.HTTP_201_CREATED
    mismatch = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students/{student_two}/transfer",
        json={"target_group_id": group_other_course["id"]},
        headers=admin_headers,
    )
    assert mismatch.status_code == status.HTTP_409_CONFLICT
    assert mismatch.json()["error"]["code"] == "transfer_course_mismatch"
    group_same_branch = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_b["id"],
        capacity=2,
    )
    assert _change_status(auth_client, admin_headers, group_same_branch["id"], "recruiting").status_code == 200
    same_branch = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students/{student_two}/transfer",
        json={"target_group_id": group_same_branch["id"]},
        headers=admin_headers,
    )
    assert same_branch.status_code == status.HTTP_409_CONFLICT
    assert same_branch.json()["error"]["code"] == "transfer_same_branch"
    branch_c = _create_branch(auth_client, admin_headers)
    group_c = _create_group(auth_client, admin_headers, course["id"], branch_c["id"], capacity=2)
    close_c = auth_client.post(
        f"{API_V1_PREFIX}/branches/{branch_c['id']}/close",
        json={"closes_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat()},
        headers=admin_headers,
    )
    assert close_c.status_code == status.HTTP_200_OK
    closed_target = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_b['id']}/students/{student_two}/transfer",
        json={"target_group_id": group_c["id"]},
        headers=admin_headers,
    )
    assert closed_target.status_code == status.HTTP_409_CONFLICT
    assert closed_target.json()["error"]["code"] == "branch_closed"
