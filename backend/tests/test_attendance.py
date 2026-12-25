"""
Интеграционные тесты модуля attendance: посещаемость занятий и отработки.
"""

import asyncio
import json
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX, hash_password_sync, settings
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


def _db_fetch(query: str, *args: Any) -> list[Any]:
    """Возвращает строки SQL-запроса через asyncpg."""

    async def run() -> list[Any]:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            return list(await connection.fetch(query, *args))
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


def _headers_for(client: TestClient, email: str) -> dict[str, str]:
    """Возвращает заголовки авторизации для существующего пользователя."""
    return _auth_headers(_login(client, email)["access_token"])


def _admin_headers(client: TestClient) -> dict[str, str]:
    """Создаёт администратора, логинит и возвращает заголовки."""
    email: str = _unique_email()
    _create_user_in_db(email, "admin", True)
    return _headers_for(client, email)


def _create_branch(client: TestClient, headers: dict[str, str], **overrides: Any) -> dict[str, Any]:
    """Создаёт тестовый публичный филиал."""
    body: dict[str, Any] = {
        "name": _unique_branch_name(),
        "city": "Москва",
        "timezone": "UTC",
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
    topics: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Создаёт тестовый офлайн-курс с темами плана."""
    body: dict[str, Any] = {
        "title": f"Test Course {uuid4().hex[:8]}",
        "slug": _unique_slug(),
        "status": "published",
        "is_public": True,
        "delivery": "offline",
        "lesson_duration_minutes": 60,
        "allowed_start_times": ["18:00"],
    }
    response = client.post(f"{API_V1_PREFIX}/courses", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    course: dict[str, Any] = response.json()
    plan_items: list[dict[str, Any]] = []

    for title in topics:
        plan_response = client.post(
            f"{API_V1_PREFIX}/courses/{course['id']}/plan-items",
            json={"title": title},
            headers=headers,
        )
        assert plan_response.status_code == status.HTTP_201_CREATED, plan_response.text
        plan_items.append(plan_response.json())

    return course, plan_items


def _create_group(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    start_date: date,
    capacity: int = 10,
    academic_head_id: str | None = None,
) -> dict[str, Any]:
    """Создаёт тестовую группу в статусе draft."""
    body: dict[str, Any] = {
        "course_id": course_id,
        "branch_id": branch_id,
        "title": f"test-group-{uuid4().hex[:8]}",
        "start_date": start_date.isoformat(),
        "capacity": capacity,
    }

    if academic_head_id is not None:
        body["academic_head_id"] = academic_head_id

    response = client.post(f"{API_V1_PREFIX}/groups", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    group: dict[str, Any] = response.json()
    return group


def _change_status(client: TestClient, headers: dict[str, str], group_id: str, target: str) -> Any:
    """Меняет статус группы через API."""
    return client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": target},
        headers=headers,
    )


def _add_staff_access(
    client: TestClient,
    admin_headers: dict[str, str],
    branch_id: str,
    user_id: UUID,
    access_level: str = "view",
) -> None:
    """Назначает сотруднику доступ к филиалу."""
    response = client.post(
        f"{API_V1_PREFIX}/branches/{branch_id}/staff",
        json={"user_id": str(user_id), "access_level": access_level},
        headers=admin_headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text


def _create_teacher(
    client: TestClient,
    admin_headers: dict[str, str],
    branch_ids: list[str],
) -> tuple[UUID, str]:
    """Создаёт преподавателя в БД и выдаёт ему доступ к филиалам."""
    email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(email, "teacher")

    for branch_id in branch_ids:
        _add_staff_access(client, admin_headers, branch_id, teacher_id)

    return teacher_id, email


def _create_head(
    client: TestClient,
    admin_headers: dict[str, str],
    branch_id: str,
) -> tuple[UUID, str]:
    """Создаёт завуча через `/admin/users` с управляемым доступом к филиалу."""
    email: str = _unique_email()
    response = client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": email,
            "password": TEST_PASSWORD,
            "full_name": "Завуч Тестовый",
            "role": "academic_head",
            "branch_id": branch_id,
            "access_level": "manage",
        },
        headers=admin_headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    return UUID(response.json()["id"]), email


def _create_active_group(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    course_id: str,
    branch_id: str,
    start_date: date,
    capacity: int = 10,
    teacher_id: UUID | None = None,
    academic_head_id: UUID | None = None,
    student_ids: list[UUID] | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Создаёт группу, зачисляет студентов и активирует её с генерацией занятий."""
    group = _create_group(
        client,
        admin_headers,
        course_id,
        branch_id,
        start_date=start_date,
        capacity=capacity,
        academic_head_id=str(academic_head_id) if academic_head_id is not None else None,
    )
    group_id: str = group["id"]
    recruiting = _change_status(client, admin_headers, group_id, "recruiting")
    assert recruiting.status_code == status.HTTP_200_OK, recruiting.text

    for student_id in student_ids or []:
        enroll = client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/students",
            json={"student_id": str(student_id)},
            headers=admin_headers,
        )
        assert enroll.status_code == status.HTTP_201_CREATED, enroll.text

    if teacher_id is not None:
        assign = client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/teachers",
            json={"teacher_id": str(teacher_id), "is_primary": True},
            headers=admin_headers,
        )
        assert assign.status_code == status.HTTP_201_CREATED, assign.text

    slots = client.put(
        f"{API_V1_PREFIX}/groups/{group_id}/schedule-slots",
        json={
            "slots": [
                {
                    "weekday": start_date.isoweekday(),
                    "starts_local_time": "18:00",
                    "format": "offline",
                }
            ]
        },
        headers=admin_headers,
    )
    assert slots.status_code == status.HTTP_200_OK, slots.text
    active = _change_status(client, admin_headers, group_id, "active")
    assert active.status_code == status.HTTP_200_OK, active.text
    lessons = _get_lessons(client, admin_headers, group_id)
    return group, lessons


def _get_lessons(client: TestClient, headers: dict[str, str], group_id: str) -> list[dict[str, Any]]:
    """Возвращает занятия группы через API."""
    response = client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=headers)
    assert response.status_code == status.HTTP_200_OK, response.text
    payload: list[dict[str, Any]] = response.json()
    return payload


def _mark_held(client: TestClient, headers: dict[str, str], lesson_id: str) -> None:
    """Отмечает занятие проведённым."""
    response = client.post(f"{API_V1_PREFIX}/lessons/{lesson_id}/held", headers=headers)
    assert response.status_code == status.HTTP_200_OK, response.text


def _put_attendance(
    client: TestClient,
    headers: dict[str, str],
    lesson_id: str,
    items: list[dict[str, Any]],
    *,
    idempotency_key: str | None = None,
    reason: str | None = None,
) -> Any:
    """Отправляет массовую отметку посещаемости."""
    body: dict[str, Any] = {"items": items}

    if reason is not None:
        body["reason"] = reason

    request_headers: dict[str, str] = dict(headers)

    if idempotency_key is not None:
        request_headers["Idempotency-Key"] = idempotency_key

    return client.put(
        f"{API_V1_PREFIX}/lessons/{lesson_id}/attendance",
        json=body,
        headers=request_headers,
    )


def _fetch_attendance_records(client: TestClient, headers: dict[str, str], lesson_id: str) -> list[dict[str, Any]]:
    """Возвращает отметки занятия через API."""
    response = client.get(f"{API_V1_PREFIX}/lessons/{lesson_id}/attendance", headers=headers)
    assert response.status_code == status.HTTP_200_OK, response.text
    payload: list[dict[str, Any]] = response.json()
    return payload


def _fetch_group_events(group_id: str) -> list[dict[str, Any]]:
    """Читает outbox-события, связанные с группой."""
    rows = _db_fetch("SELECT event_type, payload FROM outbox_events WHERE payload->>'group_id' = $1", group_id)
    events: list[dict[str, Any]] = []

    for row in rows:
        raw_payload: Any = row["payload"]
        parsed_payload: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
        events.append({"event_type": row["event_type"], "payload": parsed_payload})

    return events


def _insert_guardian_link(guardian_id: UUID, student_id: UUID) -> None:
    """Создаёт активную связь родителя со студентом напрямую в БД."""
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        guardian_id,
        student_id,
    )


def _set_branch_closed(branch_id: str) -> None:
    """Устанавливает дату закрытия филиала в прошлом напрямую в БД."""
    _db_execute(
        "UPDATE branches SET closes_at = $2 WHERE id = $1",
        UUID(branch_id),
        datetime.now(UTC) - timedelta(days=1),
    )


def _set_attendance_marked_at(attendance_id: str, marked_at: datetime) -> None:
    """Обновляет время выставления отметки напрямую в БД."""
    _db_execute(
        "UPDATE attendance SET marked_at = $2 WHERE id = $1",
        UUID(attendance_id),
        marked_at,
    )


def _update_lesson_time(lesson_id: str, starts_at: datetime, ends_at: datetime) -> None:
    """Обновляет время занятия напрямую в БД."""
    _db_execute(
        "UPDATE lessons SET starts_at = $2, ends_at = $3 WHERE id = $1",
        UUID(lesson_id),
        starts_at,
        ends_at,
    )


def test_attendance_bulk_idempotency_edit_window_and_access(
    auth_client: TestClient,
) -> None:
    """Проверяет массовую отметку, идемпотентность, окно правок и доступы чтения."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    head_id, head_email = _create_head(auth_client, admin_headers, branch["id"])
    course, _plan_items = _create_course(auth_client, admin_headers, topics=["Topic A", "Topic B"])
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, [branch["id"]])
    student_one_email: str = _unique_email()
    student_one_id: UUID = _create_user_in_db(student_one_email, "student")
    student_two_email: str = _unique_email()
    student_two_id: UUID = _create_user_in_db(student_two_email, "student")
    outsider_email: str = _unique_email()
    _create_user_in_db(outsider_email, "student")
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _insert_guardian_link(parent_id, student_two_id)
    start_date: date = date.today() + timedelta(days=30)
    group, lessons = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        start_date=start_date,
        teacher_id=teacher_id,
        academic_head_id=head_id,
        student_ids=[student_one_id, student_two_id],
    )
    lesson_id: str = lessons[0]["id"]
    _mark_held(auth_client, admin_headers, lesson_id)
    teacher_headers = _headers_for(auth_client, teacher_email)
    first_response = _put_attendance(
        auth_client,
        teacher_headers,
        lesson_id,
        [
            {"student_id": str(student_one_id), "status": "present", "comment": "ok"},
            {"student_id": str(student_two_id), "status": "absent", "comment": "no show"},
        ],
        idempotency_key="mobile-attendance-1",
    )
    assert first_response.status_code == status.HTTP_200_OK, first_response.text
    first_payload: list[dict[str, Any]] = first_response.json()
    assert len(first_payload) == 2
    by_student: dict[str, dict[str, Any]] = {item["student_id"]: item for item in first_payload}
    assert by_student[str(student_one_id)]["status"] == "present"
    assert by_student[str(student_two_id)]["status"] == "absent"
    assert by_student[str(student_one_id)]["charged"] is False
    assert by_student[str(student_one_id)]["marked_by"] == str(teacher_id)
    repeat_response = _put_attendance(
        auth_client,
        teacher_headers,
        lesson_id,
        [
            {"student_id": str(student_one_id), "status": "present", "comment": "ok"},
            {"student_id": str(student_two_id), "status": "absent", "comment": "no show"},
        ],
        idempotency_key="mobile-attendance-1",
    )
    assert repeat_response.status_code == status.HTTP_200_OK
    assert repeat_response.json() == first_payload
    rows = _db_fetch("SELECT count(*) AS count FROM attendance WHERE lesson_id = $1", UUID(lesson_id))
    assert int(rows[0]["count"]) == 2
    events = _fetch_group_events(group["id"])
    assert len([event for event in events if event["event_type"] == "attendance.marked"]) == 2

    teacher_list = _fetch_attendance_records(auth_client, teacher_headers, lesson_id)
    assert len(teacher_list) == 2
    student_one_headers = _headers_for(auth_client, student_one_email)
    student_list = _fetch_attendance_records(auth_client, student_one_headers, lesson_id)
    assert [item["student_id"] for item in student_list] == [str(student_one_id)]
    parent_headers = _headers_for(auth_client, parent_email)
    parent_list = _fetch_attendance_records(auth_client, parent_headers, lesson_id)
    assert [item["student_id"] for item in parent_list] == [str(student_two_id)]
    outsider_headers = _headers_for(auth_client, outsider_email)
    outsider_read = auth_client.get(
        f"{API_V1_PREFIX}/lessons/{lesson_id}/attendance",
        headers=outsider_headers,
    )
    assert outsider_read.status_code == status.HTTP_404_NOT_FOUND
    student_mark = _put_attendance(
        auth_client,
        student_one_headers,
        lesson_id,
        [{"student_id": str(student_one_id), "status": "present"}],
    )
    assert student_mark.status_code == status.HTTP_403_FORBIDDEN

    attendance_one_id: str = by_student[str(student_one_id)]["id"]
    correct_teacher = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{attendance_one_id}/correct",
        json={"status": "excused", "comment": "sick"},
        headers=teacher_headers,
    )
    assert correct_teacher.status_code == status.HTTP_200_OK, correct_teacher.text
    assert correct_teacher.json()["status"] == "excused"
    _set_attendance_marked_at(attendance_one_id, datetime.now(UTC) - timedelta(hours=100))
    late_teacher = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{attendance_one_id}/correct",
        json={"status": "late", "comment": "late"},
        headers=teacher_headers,
    )
    assert late_teacher.status_code == status.HTTP_403_FORBIDDEN
    assert late_teacher.json()["error"]["code"] == "attendance_edit_window_expired"
    head_headers = _headers_for(auth_client, head_email)
    late_head_without_reason = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{attendance_one_id}/correct",
        json={"status": "late", "comment": "late"},
        headers=head_headers,
    )
    assert late_head_without_reason.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert late_head_without_reason.json()["error"]["code"] == "attendance_correction_reason_required"
    late_head_with_reason = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{attendance_one_id}/correct",
        json={"status": "late", "comment": "late", "reason": "Уточнение по журналу"},
        headers=head_headers,
    )
    assert late_head_with_reason.status_code == status.HTTP_200_OK, late_head_with_reason.text
    assert late_head_with_reason.json()["status"] == "late"
    _set_attendance_marked_at(attendance_one_id, datetime.now(UTC) - timedelta(hours=100))
    bulk_late_teacher = _put_attendance(
        auth_client,
        teacher_headers,
        lesson_id,
        [{"student_id": str(student_one_id), "status": "excused"}],
    )
    assert bulk_late_teacher.status_code == status.HTTP_403_FORBIDDEN
    bulk_late_head = _put_attendance(
        auth_client,
        head_headers,
        lesson_id,
        [{"student_id": str(student_one_id), "status": "excused"}],
        reason="Исправление завуча",
    )
    assert bulk_late_head.status_code == status.HTTP_200_OK, bulk_late_head.text
    corrected_events = [
        event for event in _fetch_group_events(group["id"]) if event["event_type"] == "attendance.corrected"
    ]
    assert len(corrected_events) >= 3
    assert any(event["payload"].get("reason") == "Исправление завуча" for event in corrected_events)


def test_makeups_slots_creation_cancel_and_queue(auth_client: TestClient, monkeypatch: Any) -> None:
    """Проверяет слоты отработок, ограничения, запись, отмену, статусы и очередь."""
    admin_headers = _admin_headers(auth_client)
    branch_open = _create_branch(auth_client, admin_headers)
    branch_closed = _create_branch(auth_client, admin_headers)
    head_a_id, head_a_email = _create_head(auth_client, admin_headers, branch_open["id"])
    head_b_id, head_b_email = _create_head(auth_client, admin_headers, branch_open["id"])
    _head_other_id, head_other_email = _create_head(auth_client, admin_headers, branch_open["id"])
    course, plan_items = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2"])
    teacher_one_id, teacher_one_email = _create_teacher(
        auth_client,
        admin_headers,
        [branch_open["id"]],
    )
    teacher_two_id, teacher_two_email = _create_teacher(
        auth_client,
        admin_headers,
        [branch_open["id"], branch_closed["id"]],
    )
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    student_two_email: str = _unique_email()
    student_two_id: UUID = _create_user_in_db(student_two_email, "student")
    extra_student_id: UUID = _create_user_in_db(_unique_email(), "student")
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _insert_guardian_link(parent_id, student_id)
    day_one: date = date.today() + timedelta(days=30)
    day_two: date = date.today() + timedelta(days=31)
    day_three: date = date.today() + timedelta(days=32)
    day_four: date = date.today() + timedelta(days=33)
    day_five: date = date.today() + timedelta(days=34)
    group_a, lessons_a = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_open["id"],
        start_date=day_one,
        teacher_id=teacher_one_id,
        academic_head_id=head_a_id,
        student_ids=[student_id, student_two_id],
    )
    group_b, lessons_b = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_open["id"],
        start_date=day_two,
        teacher_id=teacher_two_id,
        academic_head_id=head_b_id,
    )
    group_closed, lessons_closed = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_closed["id"],
        start_date=day_three,
        teacher_id=teacher_two_id,
    )
    group_full, lessons_full = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_open["id"],
        start_date=day_four,
        capacity=1,
        teacher_id=teacher_one_id,
        student_ids=[extra_student_id],
    )
    group_conflict, lessons_conflict = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_open["id"],
        start_date=day_one,
        teacher_id=teacher_two_id,
    )
    group_target_two, lessons_target_two = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch_open["id"],
        start_date=day_five,
        teacher_id=teacher_two_id,
    )
    _set_branch_closed(branch_closed["id"])
    _mark_held(auth_client, admin_headers, lessons_a[0]["id"])
    _mark_held(auth_client, admin_headers, lessons_a[1]["id"])
    teacher_one_headers = _headers_for(auth_client, teacher_one_email)
    missed_mark = _put_attendance(
        auth_client,
        teacher_one_headers,
        lessons_a[0]["id"],
        [
            {"student_id": str(student_id), "status": "absent"},
            {"student_id": str(student_two_id), "status": "absent"},
        ],
    )
    assert missed_mark.status_code == status.HTTP_200_OK, missed_mark.text
    missed_two_mark = _put_attendance(
        auth_client,
        teacher_one_headers,
        lessons_a[1]["id"],
        [
            {"student_id": str(student_id), "status": "excused"},
            {"student_id": str(student_two_id), "status": "excused"},
        ],
    )
    assert missed_two_mark.status_code == status.HTTP_200_OK, missed_two_mark.text
    attendance_a1 = _fetch_attendance_records(auth_client, teacher_one_headers, lessons_a[0]["id"])
    attendance_a2 = _fetch_attendance_records(auth_client, teacher_one_headers, lessons_a[1]["id"])
    missed_one_id: str = next(item["id"] for item in attendance_a1 if item["student_id"] == str(student_id))
    missed_two_id: str = next(item["id"] for item in attendance_a2 if item["student_id"] == str(student_id))
    missed_s2_id: str = next(item["id"] for item in attendance_a1 if item["student_id"] == str(student_two_id))
    student_headers = _headers_for(auth_client, student_email)
    student_two_headers = _headers_for(auth_client, student_two_email)
    parent_headers = _headers_for(auth_client, parent_email)
    head_a_headers = _headers_for(auth_client, head_a_email)
    head_b_headers = _headers_for(auth_client, head_b_email)
    head_other_headers = _headers_for(auth_client, head_other_email)
    target_open_id: str = lessons_b[0]["id"]
    target_open_two_id: str = lessons_b[1]["id"]
    target_closed_id: str = lessons_closed[0]["id"]
    target_full_id: str = lessons_full[0]["id"]
    target_conflict_id: str = lessons_conflict[0]["id"]
    target_second_id: str = lessons_target_two[0]["id"]

    slots_response = auth_client.get(
        f"{API_V1_PREFIX}/makeups/available-slots?attendance_id={missed_one_id}",
        headers=student_headers,
    )
    assert slots_response.status_code == status.HTTP_200_OK, slots_response.text
    slots_payload: list[dict[str, Any]] = slots_response.json()
    assert {item["id"] for item in slots_payload} == {target_open_id, target_second_id}
    assert all(item["plan_item_id"] == plan_items[0]["id"] for item in slots_payload)
    assert all(item["topic_title"] == "Topic 1" for item in slots_payload)
    parent_slots = auth_client.get(
        f"{API_V1_PREFIX}/makeups/available-slots?attendance_id={missed_one_id}",
        headers=parent_headers,
    )
    assert parent_slots.status_code == status.HTTP_200_OK
    assert {item["id"] for item in parent_slots.json()} == {target_open_id, target_second_id}
    head_slots = auth_client.get(
        f"{API_V1_PREFIX}/makeups/available-slots?attendance_id={missed_one_id}",
        headers=head_a_headers,
    )
    assert head_slots.status_code == status.HTTP_200_OK
    assert {item["id"] for item in head_slots.json()} == {target_open_id, target_second_id}
    foreign_head_slots = auth_client.get(
        f"{API_V1_PREFIX}/makeups/available-slots?attendance_id={missed_one_id}",
        headers=head_b_headers,
    )
    assert foreign_head_slots.status_code == status.HTTP_404_NOT_FOUND

    wrong_topic = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_open_two_id},
        headers=student_headers,
    )
    assert wrong_topic.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert wrong_topic.json()["error"]["code"] == "makeup_topic_mismatch"
    closed_slot = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_closed_id},
        headers=student_headers,
    )
    assert closed_slot.status_code == status.HTTP_409_CONFLICT, closed_slot.text
    assert closed_slot.json()["error"]["code"] == "branch_closed"
    full_slot = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_full_id},
        headers=student_headers,
    )
    assert full_slot.status_code == status.HTTP_409_CONFLICT
    assert full_slot.json()["error"]["code"] == "makeup_slot_full"
    conflict_slot = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_conflict_id},
        headers=student_headers,
    )
    assert conflict_slot.status_code == status.HTTP_409_CONFLICT
    assert conflict_slot.json()["error"]["code"] == "makeup_time_conflict"
    created_booking = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_open_id},
        headers=student_headers,
    )
    assert created_booking.status_code == status.HTTP_201_CREATED, created_booking.text
    booking_one_id: str = created_booking.json()["id"]
    assert created_booking.json()["status"] == "booked"
    assert created_booking.json()["target_group_id"] == group_b["id"]
    assert created_booking.json()["missed_topic_title"] == "Topic 1"
    duplicate_booking = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_open_id},
        headers=student_headers,
    )
    assert duplicate_booking.status_code == status.HTTP_409_CONFLICT
    assert duplicate_booking.json()["error"]["code"] == "makeup_already_exists"
    db_booking_count = _db_fetch(
        "SELECT count(*) AS count FROM makeup_bookings WHERE missed_attendance_id = $1",
        UUID(missed_one_id),
    )
    assert int(db_booking_count[0]["count"]) == 1

    subscription_id: UUID = _db_fetchval(
        "INSERT INTO subscriptions (student_id, course_id, lessons_total, lessons_used, status) "
        "VALUES ($1, $2, 8, 0, 'active') RETURNING id",
        student_id,
        UUID(course["id"]),
    )
    _mark_held(auth_client, admin_headers, target_open_id)
    teacher_two_headers = _headers_for(auth_client, teacher_two_email)
    makeup_attendance = _put_attendance(
        auth_client,
        teacher_two_headers,
        target_open_id,
        [{"student_id": str(student_id), "status": "makeup_attended"}],
    )
    assert makeup_attendance.status_code == status.HTTP_200_OK, makeup_attendance.text
    makeup_record = next(item for item in makeup_attendance.json() if item["student_id"] == str(student_id))
    assert makeup_record["status"] == "makeup_attended"
    assert makeup_record["charged"] is False
    ledger_count = _db_fetch(
        "SELECT count(*) AS count FROM subscription_ledger WHERE subscription_id = $1",
        subscription_id,
    )
    assert int(ledger_count[0]["count"]) == 0
    student_makeups = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=student_headers)
    assert student_makeups.status_code == status.HTTP_200_OK
    booking_one_state = next(item for item in student_makeups.json() if item["id"] == booking_one_id)
    assert booking_one_state["status"] == "attended"

    second_booking = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_two_id, "target_lesson_id": target_open_two_id},
        headers=student_headers,
    )
    assert second_booking.status_code == status.HTTP_201_CREATED, second_booking.text
    booking_two_id: str = second_booking.json()["id"]
    foreign_cancel = auth_client.post(
        f"{API_V1_PREFIX}/makeups/{booking_two_id}/cancel",
        headers=student_two_headers,
    )
    assert foreign_cancel.status_code == status.HTTP_404_NOT_FOUND
    parent_cancel = auth_client.post(
        f"{API_V1_PREFIX}/makeups/{booking_two_id}/cancel",
        headers=parent_headers,
    )
    assert parent_cancel.status_code == status.HTTP_200_OK, parent_cancel.text
    assert parent_cancel.json()["status"] == "cancelled"
    assert parent_cancel.json()["cancelled_at"] is not None
    repeat_cancel = auth_client.post(
        f"{API_V1_PREFIX}/makeups/{booking_two_id}/cancel",
        headers=parent_headers,
    )
    assert repeat_cancel.status_code == status.HTTP_409_CONFLICT
    assert repeat_cancel.json()["error"]["code"] == "makeup_not_booked"
    rebook_cancelled = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_two_id, "target_lesson_id": target_open_two_id},
        headers=student_headers,
    )
    assert rebook_cancelled.status_code == status.HTTP_409_CONFLICT
    assert rebook_cancelled.json()["error"]["code"] == "makeup_already_exists"
    assert any(event["event_type"] == "makeup.cancelled" for event in _fetch_group_events(group_a["id"]))

    late_booking = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_s2_id, "target_lesson_id": target_second_id},
        headers=student_two_headers,
    )
    assert late_booking.status_code == status.HTTP_201_CREATED, late_booking.text
    booking_three_id: str = late_booking.json()["id"]
    near_start: datetime = datetime.now(UTC).replace(microsecond=0) + timedelta(minutes=30)
    _update_lesson_time(target_second_id, near_start, near_start + timedelta(minutes=60))
    late_cancel = auth_client.post(
        f"{API_V1_PREFIX}/makeups/{booking_three_id}/cancel",
        headers=student_two_headers,
    )
    assert late_cancel.status_code == status.HTTP_409_CONFLICT
    assert late_cancel.json()["error"]["code"] == "makeup_cancel_too_late"

    head_a_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=head_a_headers)
    assert head_a_queue.status_code == status.HTTP_200_OK
    assert len(head_a_queue.json()) == 3
    head_b_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=head_b_headers)
    assert head_b_queue.status_code == status.HTTP_200_OK
    assert {item["id"] for item in head_b_queue.json()} == {booking_one_id, booking_two_id}
    head_other_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=head_other_headers)
    assert head_other_queue.status_code == status.HTTP_200_OK
    assert head_other_queue.json() == []
    student_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=student_headers)
    assert {item["id"] for item in student_queue.json()} == {booking_one_id, booking_two_id}
    student_two_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=student_two_headers)
    assert [item["id"] for item in student_two_queue.json()] == [booking_three_id]
    parent_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=parent_headers)
    assert {item["id"] for item in parent_queue.json()} == {booking_one_id, booking_two_id}
    admin_queue = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=admin_headers)
    assert len(admin_queue.json()) == 3
    teacher_forbidden = auth_client.get(f"{API_V1_PREFIX}/makeups", headers=teacher_one_headers)
    assert teacher_forbidden.status_code == status.HTTP_403_FORBIDDEN

    monkeypatch.setattr(settings, "makeup_rate_limit", 1)
    rate_limited = auth_client.post(
        f"{API_V1_PREFIX}/makeups",
        json={"attendance_id": missed_one_id, "target_lesson_id": target_open_id},
        headers=student_headers,
    )
    assert rate_limited.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert rate_limited.json()["error"]["code"] == "rate_limit_exceeded"
    assert "Retry-After" in rate_limited.headers
