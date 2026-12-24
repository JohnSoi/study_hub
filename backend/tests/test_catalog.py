"""
Интеграционные тесты модуля catalog и публичного каталога.
"""

import asyncio
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from uuid import UUID, uuid4

import asyncpg
import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX, decrypt_field, hash_password_sync, settings
from tests.consts import TEST_DATABASE_DSN, TEST_HEADER_LIMIT, TEST_HEADER_REMAINING, TEST_PASSWORD


def _unique_email() -> str:
    """Возвращает уникальный тестовый email."""
    return f"test-{uuid4().hex}@example.com"


def _unique_branch_name() -> str:
    """Возвращает уникальное тестовое название филиала."""
    return f"test-branch-{uuid4().hex}"


def _unique_slug(prefix: str = "test-course") -> str:
    """Возвращает уникальный тестовый slug."""
    return f"{prefix}-{uuid4().hex[:12]}"


def _auth_headers(access_token: str) -> dict[str, str]:
    """Возвращает заголовок Authorization с Bearer-токеном."""
    return {"Authorization": f"Bearer {access_token}"}


def _db_execute(query: str, *args: Any) -> Any:
    """Выполняет SQL-запрос через asyncpg в отдельном event loop."""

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


def _create_user_in_db(email: str, role: str, has_all_branches: bool = False) -> UUID:
    """Создаёт пользователя напрямую в тестовой БД и возвращает его UUID."""
    password_hash: str = hash_password_sync(TEST_PASSWORD)
    user_id: UUID = _db_fetchval(
        "INSERT INTO users (email, password_hash, role, full_name, has_all_branches) "
        "VALUES ($1, $2, $3, 'Тестовый Пользователь', $4) RETURNING id",
        email,
        password_hash,
        role,
        has_all_branches,
    )
    return user_id


def _login_web(client: TestClient, email: str, password: str = TEST_PASSWORD) -> dict[str, Any]:
    """Выполняет web-вход и возвращает JSON ответа."""
    response = client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_200_OK, response.text
    payload: dict[str, Any] = response.json()
    return payload


def _create_admin_session(client: TestClient) -> dict[str, str]:
    """Создаёт администратора в БД, логинит и возвращает заголовки авторизации."""
    email: str = _unique_email()
    _create_user_in_db(email, "admin", True)
    return _auth_headers(_login_web(client, email)["access_token"])


def _create_branch(
    client: TestClient,
    headers: dict[str, str],
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовый филиал через API."""
    body: dict[str, Any] = {
        "name": _unique_branch_name(),
        "city": "Москва",
        "address": "ул. Тестовая, 1",
        "phone": "+79990000000",
        "email": "branch@example.com",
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
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовый курс через API."""
    body: dict[str, Any] = {
        "title": f"Test Course {uuid4().hex[:8]}",
        "slug": _unique_slug(),
        "status": "published",
        "is_public": True,
        "delivery": "offline",
        "lesson_duration_minutes": 60,
        "meeting_link_lead_minutes": 30,
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/courses", json=body, headers=headers)

    assert response.status_code == status.HTTP_201_CREATED, response.text
    payload: dict[str, Any] = response.json()
    return payload


def _insert_public_group(
    course_id: str,
    branch_id: str,
    teacher_id: str,
    *,
    start_date: date | None = None,
    capacity: int = 5,
) -> UUID:
    """Создаёт публичную recruiting-группу со слотом, преподавателем и студентом."""

    async def create() -> UUID:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            student_id: UUID = await connection.fetchval(
                "INSERT INTO users (email, password_hash, role, full_name) "
                "VALUES ($1, $2, 'student', 'Тестовый Студент') RETURNING id",
                _unique_email(),
                hash_password_sync(TEST_PASSWORD),
            )
            group_id: UUID = await connection.fetchval(
                "INSERT INTO groups (course_id, branch_id, title, status, start_date, capacity, "
                "rate_coefficient, is_public) "
                "VALUES ($1, $2, $3, 'recruiting', $4, $5, 1.00, true) RETURNING id",
                UUID(course_id),
                UUID(branch_id),
                f"test-group-{uuid4().hex[:8]}",
                start_date if start_date is not None else date.today() + timedelta(days=30),
                capacity,
            )
            await connection.execute(
                "INSERT INTO group_schedule_slots (group_id, weekday, starts_local_time, "
                "duration_minutes, format, location) VALUES ($1, 1, $2, 60, 'offline', '101')",
                group_id,
                time(18, 0),
            )
            await connection.execute(
                "INSERT INTO group_teachers (group_id, teacher_id, is_primary) VALUES ($1, $2, true)",
                group_id,
                UUID(teacher_id),
            )
            await connection.execute(
                "INSERT INTO group_students (group_id, student_id, status) VALUES ($1, $2, 'active')",
                group_id,
                student_id,
            )

            return group_id
        finally:
            await connection.close()

    return asyncio.run(create())


def test_course_plan_order_versions_and_slug_validation(auth_client: TestClient) -> None:
    """Проверяет курс, строгий порядок тем плана, версии и валидацию slug."""
    admin_headers = _create_admin_session(auth_client)
    course = _create_course(
        auth_client,
        admin_headers,
        title="Английский B1",
        slug=None,
        status="draft",
        is_public=False,
        translations=[{"locale": "en", "title": "English B1", "description": "Intermediate"}],
    )

    assert course["slug"].startswith("angliyskiy-b1")
    assert course["status"] == "draft"
    assert course["translations"][0]["locale"] == "en"
    course_id: str = course["id"]
    first = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Present Simple", "planned_minutes": 60},
        headers=admin_headers,
    )
    second = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Present Continuous"},
        headers=admin_headers,
    )
    third = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Past Simple", "position": 3},
        headers=admin_headers,
    )
    gap = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Gap", "position": 5},
        headers=admin_headers,
    )
    taken = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Taken", "position": 3},
        headers=admin_headers,
    )
    assert first.json()["position"] == 1
    assert second.json()["position"] == 2
    assert third.json()["position"] == 3
    assert gap.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert gap.json()["error"]["code"] == "plan_order_violation"
    assert taken.status_code == status.HTTP_409_CONFLICT
    assert taken.json()["error"]["code"] == "plan_position_taken"
    second_id: str = second.json()["id"]
    reorder = auth_client.patch(
        f"{API_V1_PREFIX}/plan-items/{second_id}",
        json={"position": 1},
        headers=admin_headers,
    )
    assert reorder.status_code == status.HTTP_200_OK
    assert reorder.json()["position"] == 1
    items = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        headers=admin_headers,
    ).json()
    assert [(item["position"], item["title"]) for item in items] == [
        (1, "Present Continuous"),
        (2, "Present Simple"),
        (3, "Past Simple"),
    ]
    third_id: str = third.json()["id"]
    delete_response = auth_client.delete(
        f"{API_V1_PREFIX}/plan-items/{third_id}",
        headers=admin_headers,
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT
    items_after_delete = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        headers=admin_headers,
    ).json()
    assert [item["position"] for item in items_after_delete] == [1, 2]
    first_version = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-versions",
        headers=admin_headers,
    )
    second_version = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-versions",
        headers=admin_headers,
    )
    assert first_version.status_code == status.HTTP_201_CREATED
    assert first_version.json()["version"] == 1
    assert len(first_version.json()["snapshot"]) == 2
    assert second_version.json()["version"] == 2
    duplicate_slug = _create_course(auth_client, admin_headers)
    conflict = auth_client.post(
        f"{API_V1_PREFIX}/courses",
        json={"title": "Conflict", "slug": duplicate_slug["slug"]},
        headers=admin_headers,
    )
    reserved = auth_client.post(
        f"{API_V1_PREFIX}/courses",
        json={"title": "Metrics", "slug": "metrics"},
        headers=admin_headers,
    )
    assert conflict.status_code == status.HTTP_409_CONFLICT
    assert conflict.json()["error"]["code"] == "slug_taken"
    assert reserved.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert reserved.json()["error"]["code"] == "invalid_slug"
    teacher_email: str = _unique_email()
    _create_user_in_db(teacher_email, "teacher")
    teacher_headers = _auth_headers(_login_web(auth_client, teacher_email)["access_token"])
    forbidden = auth_client.post(
        f"{API_V1_PREFIX}/courses",
        json={"title": "Teacher Course"},
        headers=teacher_headers,
    )
    assert forbidden.status_code == status.HTTP_403_FORBIDDEN


def test_subscription_plans_and_closed_branch(auth_client: TestClient) -> None:
    """Проверяет создание тарифов, валюту филиала и запрет в закрытом филиале."""
    admin_headers = _create_admin_session(auth_client)
    branch = _create_branch(auth_client, admin_headers, currency="EUR")
    course = _create_course(auth_client, admin_headers)
    course_id: str = course["id"]
    plan_response = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        json={"branch_id": branch["id"], "lessons_count": 8, "price_minor": 80000},
        headers=admin_headers,
    )

    assert plan_response.status_code == status.HTTP_201_CREATED
    assert plan_response.json()["currency"] == "EUR"
    plans = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        headers=admin_headers,
    )
    assert plans.status_code == status.HTTP_200_OK
    assert len(plans.json()) == 1
    invalid_window = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        json={
            "branch_id": branch["id"],
            "lessons_count": 4,
            "price_minor": 1000,
            "valid_from": "2027-02-01T00:00:00Z",
            "valid_to": "2027-01-01T00:00:00Z",
        },
        headers=admin_headers,
    )
    assert invalid_window.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    closed_branch = _create_branch(auth_client, admin_headers)
    close_response = auth_client.post(
        f"{API_V1_PREFIX}/branches/{closed_branch['id']}/close",
        json={"closes_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat()},
        headers=admin_headers,
    )
    assert close_response.status_code == status.HTTP_200_OK
    closed_plan = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        json={"branch_id": closed_branch["id"], "lessons_count": 4, "price_minor": 1000},
        headers=admin_headers,
    )
    assert closed_plan.status_code == status.HTTP_409_CONFLICT
    assert closed_plan.json()["error"]["code"] == "branch_closed"


def test_public_catalog_whitelist_cache_and_teachers(auth_client: TestClient) -> None:
    """Проверяет публичный каталог, whitelist-DTO, кэш, наборы и публикацию преподавателя."""
    admin_headers = _create_admin_session(auth_client)
    branch = _create_branch(auth_client, admin_headers, phone="+79995550000", email="hidden@example.com")
    course = _create_course(
        auth_client,
        admin_headers,
        title="Публичный курс",
        description="Описание",
        translations=[{"locale": "en", "title": "Public Course", "description": "Description"}],
    )
    course_id: str = course["id"]
    slug: str = course["slug"]
    auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/plan-items",
        json={"title": "Topic 1"},
        headers=admin_headers,
    )
    auth_client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        json={"branch_id": branch["id"], "lessons_count": 8, "price_minor": 900000},
        headers=admin_headers,
    )
    teacher_email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(teacher_email, "teacher")
    teacher_headers = _auth_headers(_login_web(auth_client, teacher_email)["access_token"])
    profile_update = auth_client.patch(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/profile",
        json={"display_name": "Иван Преподаватель", "bio": "Опытный преподаватель"},
        headers=teacher_headers,
    )
    assert profile_update.status_code == status.HTTP_200_OK
    assert profile_update.json()["is_public"] is False
    teacher_publish = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/profile/publish",
        headers=teacher_headers,
    )
    assert teacher_publish.status_code == status.HTTP_403_FORBIDDEN
    _insert_public_group(course_id, branch["id"], str(teacher_id))
    hidden_course = _create_course(
        auth_client,
        admin_headers,
        title="Скрытый курс",
        status="published",
        is_public=False,
    )
    public_courses_response = auth_client.get(f"{API_V1_PREFIX}/public/courses")
    public_courses: list[dict[str, Any]] = public_courses_response.json()

    assert public_courses_response.status_code == status.HTTP_200_OK
    assert slug in {item["slug"] for item in public_courses}
    assert hidden_course["slug"] not in {item["slug"] for item in public_courses}
    card = next(item for item in public_courses if item["slug"] == slug)
    assert not {"owner_id", "created_via", "is_public", "status", "phone", "email", "rates"} & set(card)
    hidden_detail = auth_client.get(f"{API_V1_PREFIX}/public/courses/{hidden_course['slug']}")
    assert hidden_detail.status_code == status.HTTP_404_NOT_FOUND
    detail_en = auth_client.get(
        f"{API_V1_PREFIX}/public/courses/{slug}",
        headers={"Accept-Language": "en-US,en;q=0.9"},
    )
    detail_payload: dict[str, Any] = detail_en.json()

    assert detail_en.status_code == status.HTTP_200_OK
    assert detail_payload["title"] == "Public Course"
    assert detail_payload["plan"] == [{"position": 1, "title": "Topic 1", "description": None, "planned_minutes": None}]
    assert detail_payload["prices"] == [
        {
            "branch_id": branch["id"],
            "city": "Москва",
            "lessons_count": 8,
            "price_minor": 900000,
            "currency": "RUB",
        }
    ]
    assert detail_payload["teachers"] == []
    publish_response = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/profile/publish",
        headers=admin_headers,
    )
    assert publish_response.status_code == status.HTTP_200_OK
    assert publish_response.json()["is_public"] is True
    assert publish_response.json()["published_by"] is not None
    detail_after_publish = auth_client.get(f"{API_V1_PREFIX}/public/courses/{slug}").json()

    assert detail_after_publish["teachers"][0]["id"] == str(teacher_id)
    public_branches = auth_client.get(f"{API_V1_PREFIX}/public/branches")
    branch_payload = public_branches.json()[0]
    assert "phone" not in branch_payload
    assert "email" not in branch_payload
    public_teachers = auth_client.get(f"{API_V1_PREFIX}/public/teachers")
    assert public_teachers.status_code == status.HTTP_200_OK
    assert [item["id"] for item in public_teachers.json()] == [str(teacher_id)]
    upcoming = auth_client.get(f"{API_V1_PREFIX}/public/upcoming-groups")
    assert upcoming.status_code == status.HTTP_200_OK
    group_item: dict[str, Any] = upcoming.json()[0]
    assert group_item["free_places"] == 4
    assert group_item["schedule"][0]["starts_local_time"] == "18:00"
    cache_update = auth_client.patch(
        f"{API_V1_PREFIX}/courses/{course_id}",
        json={"title": "Обновлённый курс"},
        headers=admin_headers,
    )
    assert cache_update.status_code == status.HTTP_200_OK
    assert auth_client.get(f"{API_V1_PREFIX}/public/courses/{slug}").json()["title"] == "Обновлённый курс"
    _db_execute(
        "UPDATE branches SET closes_at = $2 WHERE id = $1",
        UUID(branch["id"]),
        datetime.now(UTC) - timedelta(minutes=1),
    )
    auth_client.patch(
        f"{API_V1_PREFIX}/branches/{branch['id']}",
        json={"address": "Новый адрес"},
        headers=admin_headers,
    )
    assert auth_client.get(f"{API_V1_PREFIX}/public/upcoming-groups").json() == []
    assert auth_client.get(f"{API_V1_PREFIX}/public/teachers").json() == []
    unpublish = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/profile/unpublish",
        headers=admin_headers,
    )
    assert unpublish.status_code == status.HTTP_200_OK
    assert auth_client.get(f"{API_V1_PREFIX}/public/teachers/{teacher_id}").status_code == status.HTTP_404_NOT_FOUND


def test_public_leads_create_encrypt_and_validate_branch(auth_client: TestClient) -> None:
    """Проверяет публичную заявку: создание лида, шифрование телефона и проверки."""
    admin_headers = _create_admin_session(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course = _create_course(auth_client, admin_headers)
    email: str = _unique_email()
    phone: str = "+79991234567"
    response = auth_client.post(
        f"{API_V1_PREFIX}/public/leads",
        json={
            "name": "Тестовый Лид",
            "phone": phone,
            "email": email,
            "course_id": course["id"],
            "branch_id": branch["id"],
            "comment": "Хочу записаться",
        },
    )
    payload: dict[str, Any] = response.json()

    assert response.status_code == status.HTTP_201_CREATED
    assert payload["status"] == "new"
    lead_id: UUID = UUID(payload["id"])
    stored = _db_fetchval(
        "SELECT phone FROM leads WHERE id = $1",
        lead_id,
    )
    stored_source: str = _db_fetchval("SELECT source FROM leads WHERE id = $1", lead_id)
    stored_email: str = _db_fetchval("SELECT email FROM leads WHERE id = $1", lead_id)
    assert stored != phone
    assert decrypt_field(stored) == phone
    assert stored_source == "site"
    assert stored_email == email
    no_contact = auth_client.post(
        f"{API_V1_PREFIX}/public/leads",
        json={"name": "Без контактов"},
    )
    assert no_contact.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    closed_branch = _create_branch(auth_client, admin_headers)
    close_response = auth_client.post(
        f"{API_V1_PREFIX}/branches/{closed_branch['id']}/close",
        json={"closes_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat()},
        headers=admin_headers,
    )
    assert close_response.status_code == status.HTTP_200_OK
    closed_lead = auth_client.post(
        f"{API_V1_PREFIX}/public/leads",
        json={"name": "Лид", "phone": phone, "branch_id": closed_branch["id"]},
    )
    assert closed_lead.status_code == status.HTTP_409_CONFLICT
    assert closed_lead.json()["error"]["code"] == "branch_closed"
    invalid_course = auth_client.post(
        f"{API_V1_PREFIX}/public/leads",
        json={"name": "Лид", "email": email, "course_id": str(uuid4())},
    )
    assert invalid_course.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert invalid_course.json()["error"]["code"] == "course_unavailable"


def test_public_lead_rate_limit(auth_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет отдельный лимит `rl:lead:{ip_hash}` на заявки с заголовками и `429`."""
    monkeypatch.setattr(settings, "lead_rate_limit", 1)
    monkeypatch.setattr(settings, "lead_rate_window_seconds", 3600)
    body: dict[str, str] = {
        "name": "Лид",
        "email": _unique_email(),
    }
    first = auth_client.post(f"{API_V1_PREFIX}/public/leads", json=body)
    second = auth_client.post(f"{API_V1_PREFIX}/public/leads", json=body)

    assert first.status_code == status.HTTP_201_CREATED
    assert first.headers[TEST_HEADER_LIMIT] == "1"
    assert first.headers[TEST_HEADER_REMAINING] == "0"
    assert second.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert second.json()["error"]["code"] == "rate_limit_exceeded"
    assert "Retry-After" in second.headers
