"""
Интеграционные тесты модуля learning: материалы, задания, сдачи и тесты.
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
    """Создаёт тестовый курс с темами плана."""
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


def _create_teacher(
    client: TestClient,
    admin_headers: dict[str, str],
    branch_id: str,
) -> tuple[UUID, str]:
    """Создаёт преподавателя и выдаёт доступ к филиалу."""
    email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(email, "teacher")
    access = client.post(
        f"{API_V1_PREFIX}/branches/{branch_id}/staff",
        json={"user_id": str(teacher_id), "access_level": "view"},
        headers=admin_headers,
    )
    assert access.status_code == status.HTTP_201_CREATED, access.text
    return teacher_id, email


def _create_active_group(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    course_id: str,
    branch_id: str,
    teacher_id: UUID,
    student_ids: list[UUID],
) -> dict[str, Any]:
    """Создаёт активную группу с преподавателем и зачисленными студентами."""
    start_date: date = date.today() + timedelta(days=30)
    group_response = client.post(
        f"{API_V1_PREFIX}/groups",
        json={
            "course_id": course_id,
            "branch_id": branch_id,
            "title": f"test-group-{uuid4().hex[:8]}",
            "start_date": start_date.isoformat(),
            "capacity": 10,
        },
        headers=admin_headers,
    )
    assert group_response.status_code == status.HTTP_201_CREATED, group_response.text
    group: dict[str, Any] = group_response.json()
    group_id: str = group["id"]
    recruiting = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": "recruiting"},
        headers=admin_headers,
    )
    assert recruiting.status_code == status.HTTP_200_OK, recruiting.text

    for student_id in student_ids:
        enroll = client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/students",
            json={"student_id": str(student_id)},
            headers=admin_headers,
        )
        assert enroll.status_code == status.HTTP_201_CREATED, enroll.text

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
    active = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": "active"},
        headers=admin_headers,
    )
    assert active.status_code == status.HTTP_200_OK, active.text
    return group


def _fetch_group_events(group_id: str) -> list[dict[str, Any]]:
    """Читает outbox-события, связанные с группой."""
    rows = _db_fetch("SELECT event_type, payload FROM outbox_events WHERE payload->>'group_id' = $1", group_id)
    events: list[dict[str, Any]] = []

    for row in rows:
        raw_payload: Any = row["payload"]
        parsed_payload: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
        events.append({"event_type": row["event_type"], "payload": parsed_payload})

    return events


def test_materials_modules_files_and_access(auth_client: TestClient) -> None:
    """Проверяет модули, материалы text/link/file, скачивание и права доступа."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course, plan_items = _create_course(auth_client, admin_headers, topics=["Topic 1"])
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    outsider_email: str = _unique_email()
    _create_user_in_db(outsider_email, "student")
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        parent_id,
        student_id,
    )
    group = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        teacher_id=teacher_id,
        student_ids=[student_id],
    )
    group_id: str = group["id"]
    teacher_headers = _headers_for(auth_client, teacher_email)
    student_headers = _headers_for(auth_client, student_email)
    outsider_headers = _headers_for(auth_client, outsider_email)
    parent_headers = _headers_for(auth_client, parent_email)

    empty_modules = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course['id']}/modules",
        headers=teacher_headers,
    )
    assert empty_modules.status_code == status.HTTP_200_OK
    assert empty_modules.json() == []
    module_response = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/modules",
        json={"title": "Модуль 1", "description": "Введение"},
        headers=teacher_headers,
    )
    assert module_response.status_code == status.HTTP_403_FORBIDDEN
    module_response = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/modules",
        json={"title": "Модуль 1", "description": "Введение"},
        headers=admin_headers,
    )
    assert module_response.status_code == status.HTTP_201_CREATED, module_response.text
    module_id: str = module_response.json()["id"]
    assert module_response.json()["position"] == 1
    duplicate_position = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/modules",
        json={"title": "Модуль 2", "position": 1},
        headers=admin_headers,
    )
    assert duplicate_position.status_code == status.HTTP_409_CONFLICT
    assert duplicate_position.json()["error"]["code"] == "module_position_taken"

    text_material = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials",
        json={
            "type": "text",
            "title": "Конспект",
            "content": "Текст лекции",
            "module_id": module_id,
            "plan_item_id": plan_items[0]["id"],
        },
        headers=teacher_headers,
    )
    assert text_material.status_code == status.HTTP_201_CREATED, text_material.text
    assert text_material.json()["content"] == "Текст лекции"
    link_material = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials",
        json={"type": "link", "title": "Статья", "content": "https://example.com/article"},
        headers=teacher_headers,
    )
    assert link_material.status_code == status.HTTP_201_CREATED, link_material.text
    bad_link = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials",
        json={"type": "link", "title": "Плохая", "content": "not-a-url"},
        headers=teacher_headers,
    )
    assert bad_link.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    json_file_attempt = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials",
        json={"type": "file", "title": "Файл", "content": "данные"},
        headers=teacher_headers,
    )
    assert json_file_attempt.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert json_file_attempt.json()["error"]["code"] == "material_type_requires_upload"
    upload_response = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials/upload",
        data={"title": "Лекция PDF", "plan_item_id": plan_items[0]["id"]},
        files={"file": ("lecture.pdf", b"%PDF-1.4 test content", "application/pdf")},
        headers=teacher_headers,
    )
    assert upload_response.status_code == status.HTTP_201_CREATED, upload_response.text
    uploaded: dict[str, Any] = upload_response.json()
    assert uploaded["type"] == "file"
    assert uploaded["original_filename"] == "lecture.pdf"
    assert uploaded["mime_type"] == "application/pdf"
    assert uploaded["content"] is None
    assert uploaded["size_bytes"] == len(b"%PDF-1.4 test content")
    bad_upload = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials/upload",
        data={"title": "Вирус"},
        files={"file": ("bad.exe", b"MZ data", "application/x-msdownload")},
        headers=teacher_headers,
    )
    assert bad_upload.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert bad_upload.json()["error"]["code"] == "unsupported_file_type"

    student_list = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/materials", headers=student_headers)
    assert student_list.status_code == status.HTTP_200_OK
    assert len(student_list.json()) == 3
    outsider_list = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/materials", headers=outsider_headers)
    assert outsider_list.status_code == status.HTTP_404_NOT_FOUND
    parent_list = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/materials", headers=parent_headers)
    assert parent_list.status_code == status.HTTP_403_FORBIDDEN
    outsider_create = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/materials",
        json={"type": "text", "title": "Чужое", "content": "Текст"},
        headers=outsider_headers,
    )
    assert outsider_create.status_code == status.HTTP_403_FORBIDDEN
    material_id: str = uploaded["id"]
    anonymous_download = auth_client.get(f"{API_V1_PREFIX}/materials/{material_id}/download")
    assert anonymous_download.status_code == status.HTTP_401_UNAUTHORIZED
    student_download = auth_client.get(
        f"{API_V1_PREFIX}/materials/{material_id}/download",
        headers=student_headers,
    )
    assert student_download.status_code == status.HTTP_200_OK, student_download.text
    assert student_download.content == b"%PDF-1.4 test content"
    assert student_download.headers["content-type"] == "application/pdf"
    assert "attachment" in student_download.headers["content-disposition"]
    assert student_download.headers["x-content-type-options"] == "nosniff"
    assert "no-store" in student_download.headers["cache-control"]
    outsider_download = auth_client.get(
        f"{API_V1_PREFIX}/materials/{material_id}/download",
        headers=outsider_headers,
    )
    assert outsider_download.status_code == status.HTTP_404_NOT_FOUND
    parent_download = auth_client.get(
        f"{API_V1_PREFIX}/materials/{material_id}/download",
        headers=parent_headers,
    )
    assert parent_download.status_code == status.HTTP_403_FORBIDDEN
    non_file_download = auth_client.get(
        f"{API_V1_PREFIX}/materials/{text_material.json()['id']}/download",
        headers=student_headers,
    )
    assert non_file_download.status_code == status.HTTP_404_NOT_FOUND


def test_assignments_submissions_deadline_and_grading(auth_client: TestClient) -> None:
    """Проверяет задания, перезапись сдачи, дедлайн, оценивание и права доступа."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course, plan_items = _create_course(auth_client, admin_headers, topics=["Topic 1"])
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    other_student_email: str = _unique_email()
    _create_user_in_db(other_student_email, "student")
    outsider_email: str = _unique_email()
    _create_user_in_db(outsider_email, "student")
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        parent_id,
        student_id,
    )
    group = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        teacher_id=teacher_id,
        student_ids=[student_id],
    )
    group_id: str = group["id"]
    teacher_headers = _headers_for(auth_client, teacher_email)
    student_headers = _headers_for(auth_client, student_email)
    outsider_headers = _headers_for(auth_client, outsider_email)
    parent_headers = _headers_for(auth_client, parent_email)
    due_at: datetime = datetime.now(UTC) + timedelta(days=5)
    created = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/assignments",
        json={
            "title": "Эссе",
            "description": "Напишите эссе",
            "plan_item_id": plan_items[0]["id"],
            "due_at": due_at.isoformat(),
            "max_score": 10,
        },
        headers=teacher_headers,
    )
    assert created.status_code == status.HTTP_201_CREATED, created.text
    assignment_id: str = created.json()["id"]
    assert created.json()["max_score"] == 10
    list_for_student = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/assignments", headers=student_headers)
    assert list_for_student.status_code == status.HTTP_200_OK
    assert [item["id"] for item in list_for_student.json()] == [assignment_id]
    outsider_list = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/assignments", headers=outsider_headers)
    assert outsider_list.status_code == status.HTTP_404_NOT_FOUND
    parent_list = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/assignments", headers=parent_headers)
    assert parent_list.status_code == status.HTTP_403_FORBIDDEN

    first_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "Первый вариант"},
        headers=student_headers,
    )
    assert first_submit.status_code == status.HTTP_201_CREATED, first_submit.text
    assert first_submit.json()["status"] == "submitted"
    assert first_submit.json()["is_late"] is False
    submission_id: str = first_submit.json()["id"]
    second_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "Исправленный вариант"},
        files={"file": ("essay.txt", b"final essay", "text/plain")},
        headers=student_headers,
    )
    assert second_submit.status_code == status.HTTP_201_CREATED, second_submit.text
    assert second_submit.json()["id"] == submission_id
    assert second_submit.json()["text_answer"] == "Исправленный вариант"
    assert second_submit.json()["original_filename"] == "essay.txt"
    own = auth_client.get(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        headers=student_headers,
    )
    assert own.status_code == status.HTTP_200_OK
    assert own.json()["id"] == submission_id
    outsider_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "Чужой"},
        headers=outsider_headers,
    )
    assert outsider_submit.status_code == status.HTTP_404_NOT_FOUND
    parent_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "Родитель"},
        headers=parent_headers,
    )
    assert parent_submit.status_code == status.HTTP_403_FORBIDDEN
    empty_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "   "},
        headers=student_headers,
    )
    assert empty_submit.status_code == status.HTTP_201_CREATED
    assert empty_submit.json()["text_answer"] is None
    file_download_student = auth_client.get(
        f"{API_V1_PREFIX}/submissions/{submission_id}/file",
        headers=student_headers,
    )
    assert file_download_student.status_code == status.HTTP_200_OK
    assert file_download_student.content == b"final essay"
    file_download_teacher = auth_client.get(
        f"{API_V1_PREFIX}/submissions/{submission_id}/file",
        headers=teacher_headers,
    )
    assert file_download_teacher.status_code == status.HTTP_200_OK
    file_download_outsider = auth_client.get(
        f"{API_V1_PREFIX}/submissions/{submission_id}/file",
        headers=outsider_headers,
    )
    assert file_download_outsider.status_code == status.HTTP_404_NOT_FOUND
    file_download_parent = auth_client.get(
        f"{API_V1_PREFIX}/submissions/{submission_id}/file",
        headers=parent_headers,
    )
    assert file_download_parent.status_code == status.HTTP_403_FORBIDDEN
    anonymous_file = auth_client.get(f"{API_V1_PREFIX}/submissions/{submission_id}/file")
    assert anonymous_file.status_code == status.HTTP_401_UNAUTHORIZED
    list_submissions_student = auth_client.get(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submissions",
        headers=student_headers,
    )
    assert list_submissions_student.status_code == status.HTTP_403_FORBIDDEN
    list_submissions_teacher = auth_client.get(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submissions",
        headers=teacher_headers,
    )
    assert list_submissions_teacher.status_code == status.HTTP_200_OK
    assert len(list_submissions_teacher.json()) == 1

    bad_score = auth_client.patch(
        f"{API_V1_PREFIX}/submissions/{submission_id}/grade",
        json={"score": 99, "feedback": "Слишком много"},
        headers=teacher_headers,
    )
    assert bad_score.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert bad_score.json()["error"]["code"] == "score_out_of_range"
    graded = auth_client.patch(
        f"{API_V1_PREFIX}/submissions/{submission_id}/grade",
        json={"score": 9, "feedback": "Хорошая работа"},
        headers=teacher_headers,
    )
    assert graded.status_code == status.HTTP_200_OK, graded.text
    assert graded.json()["status"] == "graded"
    assert graded.json()["score"] == 9
    assert graded.json()["feedback"] == "Хорошая работа"
    events = _fetch_group_events(group_id)
    assert any(event["event_type"] == "assignment.graded" for event in events)
    resubmit_graded = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment_id}/submission",
        data={"text_answer": "Ещё раз"},
        headers=student_headers,
    )
    assert resubmit_graded.status_code == status.HTTP_409_CONFLICT
    assert resubmit_graded.json()["error"]["code"] == "already_graded"

    past_assignment = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/assignments",
        json={
            "title": "Старое задание",
            "due_at": (datetime.now(UTC) - timedelta(days=1)).isoformat(),
            "max_score": 5,
            "allow_late": False,
        },
        headers=teacher_headers,
    )
    assert past_assignment.status_code == status.HTTP_201_CREATED
    late_submit = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{past_assignment.json()['id']}/submission",
        data={"text_answer": "Поздно"},
        headers=student_headers,
    )
    assert late_submit.status_code == status.HTTP_409_CONFLICT
    assert late_submit.json()["error"]["code"] == "deadline_passed"
    late_allowed = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/assignments",
        json={
            "title": "Позднее задание",
            "due_at": (datetime.now(UTC) - timedelta(days=1)).isoformat(),
            "max_score": 5,
            "allow_late": True,
        },
        headers=teacher_headers,
    )
    assert late_allowed.status_code == status.HTTP_201_CREATED
    late_ok = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{late_allowed.json()['id']}/submission",
        data={"text_answer": "Поздно, но можно"},
        headers=student_headers,
    )
    assert late_ok.status_code == status.HTTP_201_CREATED
    assert late_ok.json()["is_late"] is True


def test_quizzes_autocheck_expiry_window_and_attempt_limits(
    auth_client: TestClient,
    monkeypatch: Any,
) -> None:
    """Проверяет вопросы теста, скрытие ответов, автопроверку, истечение и лимиты."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course, _plan_items = _create_course(auth_client, admin_headers, topics=["Topic 1"])
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    outsider_email: str = _unique_email()
    _create_user_in_db(outsider_email, "student")
    group = _create_active_group(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        teacher_id=teacher_id,
        student_ids=[student_id],
    )
    group_id: str = group["id"]
    teacher_headers = _headers_for(auth_client, teacher_email)
    student_headers = _headers_for(auth_client, student_email)
    outsider_headers = _headers_for(auth_client, outsider_email)
    quiz_response = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        json={
            "title": "Тест 1",
            "time_limit_minutes": 30,
            "max_attempts": 2,
            "passing_score": 60,
        },
        headers=teacher_headers,
    )
    assert quiz_response.status_code == status.HTTP_201_CREATED, quiz_response.text
    quiz_id: str = quiz_response.json()["id"]
    assert quiz_response.json()["status"] == "draft"
    publish_empty = auth_client.patch(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}",
        json={"status": "published"},
        headers=teacher_headers,
    )
    assert publish_empty.status_code == status.HTTP_409_CONFLICT
    assert publish_empty.json()["error"]["code"] == "quiz_has_no_questions"
    direct_publish = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        json={"title": "Сразу опубликованный", "status": "published"},
        headers=teacher_headers,
    )
    assert direct_publish.status_code == status.HTTP_409_CONFLICT
    invalid_options = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={"type": "single_choice", "text": "Вопрос", "options": ["A", "A"], "correct_answer": "A"},
        headers=teacher_headers,
    )
    assert invalid_options.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert invalid_options.json()["error"]["code"] == "invalid_question_options"
    invalid_answer = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={"type": "single_choice", "text": "Вопрос", "options": ["A", "B"], "correct_answer": "C"},
        headers=teacher_headers,
    )
    assert invalid_answer.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert invalid_answer.json()["error"]["code"] == "invalid_correct_answer"
    q_single = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={
            "type": "single_choice",
            "text": "Столица Франции?",
            "options": ["Париж", "Лондон"],
            "correct_answer": "Париж",
            "points": 2,
        },
        headers=teacher_headers,
    )
    assert q_single.status_code == status.HTTP_201_CREATED, q_single.text
    q_multiple = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={
            "type": "multiple_choice",
            "text": "Языки программирования",
            "options": ["Python", "HTML", "Java"],
            "correct_answer": ["Python", "Java"],
            "points": 2,
        },
        headers=teacher_headers,
    )
    assert q_multiple.status_code == status.HTTP_201_CREATED, q_multiple.text
    q_short = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={
            "type": "short_text",
            "text": "Название языка",
            "correct_answer": " Python ",
            "points": 1,
        },
        headers=teacher_headers,
    )
    assert q_short.status_code == status.HTTP_201_CREATED, q_short.text
    question_ids: dict[str, str] = {
        "single": q_single.json()["id"],
        "multiple": q_multiple.json()["id"],
        "short": q_short.json()["id"],
    }
    draft_questions_for_student = auth_client.get(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        headers=student_headers,
    )
    assert draft_questions_for_student.status_code == status.HTTP_200_OK
    assert draft_questions_for_student.json() == []
    detail = auth_client.get(f"{API_V1_PREFIX}/quizzes/{quiz_id}", headers=teacher_headers)
    assert detail.status_code == status.HTTP_200_OK
    assert len(detail.json()["questions"]) == 3
    assert detail.json()["questions"][0]["correct_answer"] == "Париж"
    student_detail = auth_client.get(f"{API_V1_PREFIX}/quizzes/{quiz_id}", headers=student_headers)
    assert student_detail.status_code == status.HTTP_403_FORBIDDEN
    published = auth_client.patch(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}",
        json={"status": "published"},
        headers=teacher_headers,
    )
    assert published.status_code == status.HTTP_200_OK, published.text
    assert published.json()["status"] == "published"
    assert any(event["event_type"] == "quiz.published" for event in _fetch_group_events(group_id))
    add_after_publish = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={"type": "short_text", "text": "Ещё вопрос", "correct_answer": "Ответ"},
        headers=teacher_headers,
    )
    assert add_after_publish.status_code == status.HTTP_409_CONFLICT
    assert add_after_publish.json()["error"]["code"] == "quiz_not_draft"
    student_quizzes = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/quizzes", headers=student_headers)
    assert student_quizzes.status_code == status.HTTP_200_OK
    assert [item["id"] for item in student_quizzes.json()] == [quiz_id]

    outsider_start = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=outsider_headers)
    assert outsider_start.status_code == status.HTTP_404_NOT_FOUND
    started = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=student_headers)
    assert started.status_code == status.HTTP_201_CREATED, started.text
    started_payload: dict[str, Any] = started.json()
    assert started_payload["status"] == "in_progress"
    assert len(started_payload["questions"]) == 3
    assert all("correct_answer" not in question for question in started_payload["questions"])
    resumed = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=student_headers)
    assert resumed.status_code == status.HTTP_201_CREATED
    assert resumed.json()["id"] == started_payload["id"]
    assert resumed.json()["attempt_number"] == 1
    attempt_id: str = started_payload["id"]
    partial_submit = auth_client.post(
        f"{API_V1_PREFIX}/quiz-attempts/{attempt_id}/submit",
        json={
            "answers": {
                question_ids["single"]: "Париж",
                question_ids["multiple"]: ["Python"],
                question_ids["short"]: "python",
            }
        },
        headers=student_headers,
    )
    assert partial_submit.status_code == status.HTTP_200_OK, partial_submit.text
    result_payload: dict[str, Any] = partial_submit.json()
    assert result_payload["status"] == "completed"
    assert result_payload["score_percent"] == 60
    assert result_payload["passed"] is True
    assert "correct_answer" not in result_payload
    repeat_submit = auth_client.post(
        f"{API_V1_PREFIX}/quiz-attempts/{attempt_id}/submit",
        json={"answers": {}},
        headers=student_headers,
    )
    assert repeat_submit.status_code == status.HTTP_409_CONFLICT
    assert repeat_submit.json()["error"]["code"] == "attempt_already_completed"
    second_start = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=student_headers)
    assert second_start.status_code == status.HTTP_201_CREATED
    second_attempt_id: str = second_start.json()["id"]
    assert second_start.json()["attempt_number"] == 2
    full_submit = auth_client.post(
        f"{API_V1_PREFIX}/quiz-attempts/{second_attempt_id}/submit",
        json={
            "answers": {
                question_ids["single"]: "Париж",
                question_ids["multiple"]: ["Python", "Java"],
                question_ids["short"]: "  PYTHON  ",
            }
        },
        headers=student_headers,
    )
    assert full_submit.status_code == status.HTTP_200_OK, full_submit.text
    assert full_submit.json()["score_percent"] == 100
    assert full_submit.json()["passed"] is True
    limit_reached = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=student_headers)
    assert limit_reached.status_code == status.HTTP_409_CONFLICT
    assert limit_reached.json()["error"]["code"] == "attempt_limit_reached"

    expire_quiz = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        json={"title": "Тест с истечением", "max_attempts": 5},
        headers=teacher_headers,
    )
    assert expire_quiz.status_code == status.HTTP_201_CREATED
    expire_quiz_id: str = expire_quiz.json()["id"]
    expire_question = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{expire_quiz_id}/questions",
        json={"type": "short_text", "text": "2+2?", "correct_answer": "4", "points": 1},
        headers=teacher_headers,
    )
    assert expire_question.status_code == status.HTTP_201_CREATED
    publish_expire = auth_client.patch(
        f"{API_V1_PREFIX}/quizzes/{expire_quiz_id}",
        json={"status": "published"},
        headers=teacher_headers,
    )
    assert publish_expire.status_code == status.HTTP_200_OK
    expire_start = auth_client.post(f"{API_V1_PREFIX}/quizzes/{expire_quiz_id}/attempts", headers=student_headers)
    assert expire_start.status_code == status.HTTP_201_CREATED
    expired_attempt_id: str = expire_start.json()["id"]
    _db_execute(
        "UPDATE quiz_attempts SET expires_at = $2 WHERE id = $1",
        UUID(expired_attempt_id),
        datetime.now(UTC) - timedelta(minutes=1),
    )
    expired_submit = auth_client.post(
        f"{API_V1_PREFIX}/quiz-attempts/{expired_attempt_id}/submit",
        json={"answers": {expire_question.json()["id"]: "4"}},
        headers=student_headers,
    )
    assert expired_submit.status_code == status.HTTP_409_CONFLICT
    assert expired_submit.json()["error"]["code"] == "attempt_expired"
    expired_row = _db_fetch(
        "SELECT status FROM quiz_attempts WHERE id = $1",
        UUID(expired_attempt_id),
    )
    assert expired_row[0]["status"] == "expired"

    future_quiz = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        json={
            "title": "Будущий тест",
            "available_from": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            "available_until": (datetime.now(UTC) + timedelta(days=2)).isoformat(),
        },
        headers=teacher_headers,
    )
    assert future_quiz.status_code == status.HTTP_201_CREATED
    future_quiz_id: str = future_quiz.json()["id"]
    future_question = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{future_quiz_id}/questions",
        json={"type": "single_choice", "text": "1+1?", "options": ["1", "2"], "correct_answer": "2"},
        headers=teacher_headers,
    )
    assert future_question.status_code == status.HTTP_201_CREATED
    publish_future = auth_client.patch(
        f"{API_V1_PREFIX}/quizzes/{future_quiz_id}",
        json={"status": "published"},
        headers=teacher_headers,
    )
    assert publish_future.status_code == status.HTTP_200_OK
    not_available = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{future_quiz_id}/attempts",
        headers=student_headers,
    )
    assert not_available.status_code == status.HTTP_409_CONFLICT
    assert not_available.json()["error"]["code"] == "quiz_not_available"

    monkeypatch.setattr(settings, "quiz_start_rate_limit", 1)
    limited = auth_client.post(f"{API_V1_PREFIX}/quizzes/{future_quiz_id}/attempts", headers=student_headers)
    assert limited.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert limited.json()["error"]["code"] == "rate_limit_exceeded"
    assert "Retry-After" in limited.headers
