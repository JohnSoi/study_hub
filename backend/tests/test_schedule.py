"""
Интеграционные тесты модуля schedule: занятия, переносы, календарь и iCal.
"""

import asyncio
import json
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.parse import urlparse
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient
from icalendar import Calendar
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.core import API_V1_PREFIX, hash_password_sync
from app.modules.schedule import process_missing_meeting_links
from tests.consts import TEST_DATABASE_DSN, TEST_DATABASE_URL, TEST_PASSWORD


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
    topics: list[str] | None = None,
    **overrides: Any,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Создаёт тестовый курс с темами плана."""
    topic_titles: list[str] = topics if topics is not None else ["Topic 1"]
    body: dict[str, Any] = {
        "title": f"Test Course {uuid4().hex[:8]}",
        "slug": _unique_slug(),
        "status": "published",
        "is_public": True,
        "delivery": "offline",
        "lesson_duration_minutes": 60,
        "allowed_start_times": ["18:00"],
    }
    body.update(overrides)
    response = client.post(f"{API_V1_PREFIX}/courses", json=body, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    course: dict[str, Any] = response.json()
    plan_items: list[dict[str, Any]] = []

    for title in topic_titles:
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
    start_date: date | None = None,
    **overrides: Any,
) -> dict[str, Any]:
    """Создаёт тестовую группу в статусе draft."""
    start: date = start_date if start_date is not None else date.today() + timedelta(days=30)
    body: dict[str, Any] = {
        "course_id": course_id,
        "branch_id": branch_id,
        "title": f"test-group-{uuid4().hex[:8]}",
        "start_date": start.isoformat(),
        "capacity": 10,
    }
    body.update(overrides)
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


def _set_slots(client: TestClient, headers: dict[str, str], group_id: str, slots: list[dict[str, Any]]) -> Any:
    """Заменяет шаблон расписания группы."""
    return client.put(
        f"{API_V1_PREFIX}/groups/{group_id}/schedule-slots",
        json={"slots": slots},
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


def _assign_teacher(
    client: TestClient,
    headers: dict[str, str],
    group_id: str,
    teacher_id: UUID,
) -> None:
    """Назначает преподавателя на группу."""
    response = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text


def _create_staff_via_api(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    role: str,
    branch_id: str,
    access_level: str = "manage",
) -> tuple[UUID, str]:
    """Создаёт сотрудника через `/admin/users` и возвращает его UUID и email."""
    email: str = _unique_email()
    response = client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": email,
            "password": TEST_PASSWORD,
            "full_name": f"Сотрудник {role}",
            "role": role,
            "branch_id": branch_id,
            "access_level": access_level,
        },
        headers=admin_headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    return UUID(response.json()["id"]), email


def _activate_group(client: TestClient, headers: dict[str, str], group_id: str) -> None:
    """Переводит группу в статус active с проверкой успеха."""
    response = _change_status(client, headers, group_id, "active")
    assert response.status_code == status.HTTP_200_OK, response.text


def _get_lessons(client: TestClient, headers: dict[str, str], group_id: str) -> list[dict[str, Any]]:
    """Возвращает занятия группы через API."""
    response = client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=headers)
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


def _process_missing_links() -> int:
    """Запускает проверку пропущенных онлайн-ссылок с отдельным движком БД."""

    async def run() -> int:
        engine: AsyncEngine = create_async_engine(TEST_DATABASE_URL)
        session_factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)

        try:
            async with session_factory() as session:
                return await process_missing_meeting_links(session)
        finally:
            await engine.dispose()

    return asyncio.run(run())


def _update_lesson_time(lesson_id: str, starts_at: datetime, ends_at: datetime) -> None:
    """Обновляет время занятия напрямую в БД."""
    _db_execute(
        "UPDATE lessons SET starts_at = $2, ends_at = $3 WHERE id = $1",
        UUID(lesson_id),
        starts_at,
        ends_at,
    )


def test_lesson_generation_dst_reschedule_and_plan_order(auth_client: TestClient) -> None:
    """Проверяет генерацию с учётом DST, перенос одного занятия и строгий порядок тем."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers, timezone="Europe/Berlin")
    course, plan_items = _create_course(
        auth_client,
        admin_headers,
        topics=["Topic 1", "Topic 2", "Topic 3"],
        allowed_start_times=["18:00"],
    )
    teacher_email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(teacher_email, "teacher")
    _add_staff_access(auth_client, admin_headers, branch["id"], teacher_id)
    group = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch["id"],
        start_date=date(2028, 3, 20),
    )
    group_id: str = group["id"]
    assert _change_status(auth_client, admin_headers, group_id, "recruiting").status_code == 200
    _assign_teacher(auth_client, admin_headers, group_id, teacher_id)
    no_slots = _change_status(auth_client, admin_headers, group_id, "active")
    assert no_slots.status_code == status.HTTP_409_CONFLICT
    assert no_slots.json()["error"]["code"] == "group_schedule_required"
    slots_response = _set_slots(
        auth_client,
        admin_headers,
        group_id,
        [{"weekday": 1, "starts_local_time": "18:00", "format": "offline", "location": "101"}],
    )
    assert slots_response.status_code == status.HTTP_200_OK
    _activate_group(auth_client, admin_headers, group_id)
    lessons = _get_lessons(auth_client, admin_headers, group_id)
    assert len(lessons) == 3
    assert [item["plan_item_position"] for item in lessons] == [1, 2, 3]
    assert [item["plan_item_id"] for item in lessons] == [item["id"] for item in plan_items]
    first_start: datetime = datetime.fromisoformat(lessons[0]["starts_at"].replace("Z", "+00:00"))
    second_start: datetime = datetime.fromisoformat(lessons[1]["starts_at"].replace("Z", "+00:00"))
    third_start: datetime = datetime.fromisoformat(lessons[2]["starts_at"].replace("Z", "+00:00"))
    assert first_start == datetime(2028, 3, 20, 17, 0, tzinfo=UTC)
    assert second_start == datetime(2028, 3, 27, 16, 0, tzinfo=UTC)
    assert third_start == datetime(2028, 4, 3, 16, 0, tzinfo=UTC)

    violation = auth_client.post(f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/held", headers=admin_headers)
    assert violation.status_code == status.HTTP_409_CONFLICT
    assert violation.json()["error"]["code"] == "plan_order_violation"
    held_first = auth_client.post(f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/held", headers=admin_headers)
    assert held_first.status_code == status.HTTP_200_OK
    assert held_first.json()["status"] == "held"

    new_time: datetime = datetime.now(UTC).replace(microsecond=0) + timedelta(days=40)
    rescheduled = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/reschedule",
        json={"new_starts_at": new_time.isoformat(), "reason": "Болезнь"},
        headers=admin_headers,
    )
    assert rescheduled.status_code == status.HTTP_200_OK, rescheduled.text
    rescheduled_start: datetime = datetime.fromisoformat(rescheduled.json()["starts_at"].replace("Z", "+00:00"))
    assert rescheduled_start == new_time
    assert rescheduled.json()["is_rescheduled"] is True
    lessons_after = _get_lessons(auth_client, admin_headers, group_id)
    by_id: dict[str, dict[str, Any]] = {item["id"]: item for item in lessons_after}
    assert by_id[lessons[0]["id"]]["starts_at"] == lessons[0]["starts_at"]
    assert by_id[lessons[2]["id"]]["starts_at"] == lessons[2]["starts_at"]
    assert by_id[lessons[1]["id"]]["starts_at"] == rescheduled.json()["starts_at"]
    ordered_positions = [
        item["plan_item_position"] for item in sorted(lessons_after, key=lambda x: x["plan_item_position"])
    ]
    assert ordered_positions == [1, 2, 3]
    history = auth_client.get(
        f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/reschedules",
        headers=admin_headers,
    )
    assert history.status_code == status.HTTP_200_OK
    assert len(history.json()) == 1
    assert history.json()[0]["reason"] == "Болезнь"
    conflict = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[2]['id']}/reschedule",
        json={"new_starts_at": new_time.isoformat(), "reason": "Конфликт"},
        headers=admin_headers,
    )
    assert conflict.status_code == status.HTTP_409_CONFLICT
    assert conflict.json()["error"]["code"] in {"teacher_schedule_conflict", "group_schedule_conflict"}
    past = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[2]['id']}/reschedule",
        json={"new_starts_at": (datetime.now(UTC) - timedelta(days=1)).isoformat(), "reason": "Прошлое"},
        headers=admin_headers,
    )
    assert past.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    events = _fetch_group_events(group_id)
    assert any(event["event_type"] == "lesson.rescheduled" for event in events)
    calendar_start: str = (date.today() - timedelta(days=1)).isoformat()
    calendar_end: str = (date.today() + timedelta(days=120)).isoformat()
    calendar = auth_client.get(
        f"{API_V1_PREFIX}/calendar?from={calendar_start}&to={calendar_end}&tz=UTC",
        headers=admin_headers,
    )
    assert calendar.status_code == status.HTTP_200_OK
    moved_events = [item for item in calendar.json() if item["id"] == lessons[1]["id"]]
    assert len(moved_events) == 1
    assert moved_events[0]["is_rescheduled"] is True


def test_cancel_school_replacement_and_online_links(auth_client: TestClient) -> None:
    """Проверяет отмену школой, новое занятие по теме, онлайн-ссылку и уведомление о пропуске."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(
        auth_client,
        admin_headers,
        timezone="UTC",
        is_online=True,
        city=None,
    )
    course, plan_items = _create_course(
        auth_client,
        admin_headers,
        topics=["Online Topic 1", "Online Topic 2"],
        delivery="online",
        allowed_start_times=["18:00"],
        meeting_link_lead_minutes=60,
    )
    teacher_email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(teacher_email, "teacher")
    _add_staff_access(auth_client, admin_headers, branch["id"], teacher_id)
    group = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch["id"],
        start_date=date.today() + timedelta(days=30),
    )
    group_id: str = group["id"]
    assert _change_status(auth_client, admin_headers, group_id, "recruiting").status_code == 200
    _assign_teacher(auth_client, admin_headers, group_id, teacher_id)
    slots_response = _set_slots(
        auth_client,
        admin_headers,
        group_id,
        [{"weekday": 1, "starts_local_time": "18:00", "format": "online"}],
    )
    assert slots_response.status_code == status.HTTP_200_OK
    _activate_group(auth_client, admin_headers, group_id)
    lessons = _get_lessons(auth_client, admin_headers, group_id)
    assert len(lessons) == 2
    assert all(item["format"] == "online" for item in lessons)
    assert all(item["meeting_url"] is None for item in lessons)

    published = auth_client.put(
        f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/meeting-link",
        json={"meeting_url": "https://meet.example.com/room-1"},
        headers=admin_headers,
    )
    assert published.status_code == status.HTTP_200_OK, published.text
    assert published.json()["meeting_url"] == "https://meet.example.com/room-1"
    assert published.json()["meeting_link_published_at"] is not None

    near_start: datetime = datetime.now(UTC).replace(microsecond=0) + timedelta(minutes=10)
    _update_lesson_time(lessons[0]["id"], near_start, near_start + timedelta(minutes=60))
    assert _process_missing_links() >= 1
    assert _process_missing_links() == 0
    events = _fetch_group_events(group_id)
    missing_events = [event for event in events if event["event_type"] == "lesson.meeting_link_missing"]
    assert len(missing_events) == 1
    assert missing_events[0]["payload"]["lesson_id"] == lessons[0]["id"]
    assert any(event["event_type"] == "lesson.meeting_link_published" for event in events)

    cancelled = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/cancel-by-school",
        json={"reason": "Праздничный день"},
        headers=admin_headers,
    )
    assert cancelled.status_code == status.HTTP_200_OK, cancelled.text
    assert cancelled.json()["status"] == "cancelled_by_school"
    assert cancelled.json()["cancellation_reason"] == "Праздничный день"
    assert any(event["event_type"] == "lesson.cancelled" for event in _fetch_group_events(group_id))

    held_first = auth_client.post(f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/held", headers=admin_headers)
    assert held_first.status_code == status.HTTP_200_OK
    replacement_time: datetime = datetime.now(UTC).replace(microsecond=0) + timedelta(days=5)
    replacement = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/lessons",
        json={
            "plan_item_id": plan_items[1]["id"],
            "starts_at": replacement_time.isoformat(),
            "format": "online",
        },
        headers=admin_headers,
    )
    assert replacement.status_code == status.HTTP_201_CREATED, replacement.text
    replacement_lessons = replacement.json()
    assert len(replacement_lessons) == 1
    assert replacement_lessons[0]["plan_item_id"] == plan_items[1]["id"]
    assert replacement_lessons[0]["status"] == "planned"
    held_replacement = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{replacement_lessons[0]['id']}/held",
        headers=admin_headers,
    )
    assert held_replacement.status_code == status.HTTP_200_OK, held_replacement.text
    assert held_replacement.json()["status"] == "held"
    repeat_generation = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/lessons",
        json={},
        headers=admin_headers,
    )
    assert repeat_generation.status_code == status.HTTP_409_CONFLICT
    assert repeat_generation.json()["error"]["code"] == "lessons_already_generated"


def test_change_request_student_and_academic_head(auth_client: TestClient) -> None:
    """Проверяет запрос студента на перенос и его одобрение завучем группы."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers, timezone="UTC")
    head_id, head_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch["id"],
        access_level="manage",
    )
    course, _plan_items = _create_course(
        auth_client,
        admin_headers,
        topics=["Topic A", "Topic B"],
        allowed_start_times=["18:00"],
    )
    teacher_email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(teacher_email, "teacher")
    _add_staff_access(auth_client, admin_headers, branch["id"], teacher_id)
    group = _create_group(
        auth_client,
        admin_headers,
        course["id"],
        branch["id"],
        start_date=date.today() + timedelta(days=30),
        academic_head_id=str(head_id),
    )
    group_id: str = group["id"]
    assert _change_status(auth_client, admin_headers, group_id, "recruiting").status_code == 200
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    enroll = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/students",
        json={"student_id": str(student_id)},
        headers=admin_headers,
    )
    assert enroll.status_code == status.HTTP_201_CREATED
    _assign_teacher(auth_client, admin_headers, group_id, teacher_id)
    assert (
        _set_slots(
            auth_client,
            admin_headers,
            group_id,
            [{"weekday": 1, "starts_local_time": "18:00", "format": "offline"}],
        ).status_code
        == 200
    )
    _activate_group(auth_client, admin_headers, group_id)
    lessons = _get_lessons(auth_client, admin_headers, group_id)
    requested_time: datetime = (datetime.now(UTC) + timedelta(days=70)).replace(
        hour=12,
        minute=0,
        second=0,
        microsecond=0,
    )
    student_headers = _auth_headers(_login(auth_client, student_email)["access_token"])
    created = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/change-requests",
        json={"requested_starts_at": requested_time.isoformat(), "reason": "Соревнования"},
        headers=student_headers,
    )
    assert created.status_code == status.HTTP_201_CREATED, created.text
    assert created.json()["status"] == "pending"
    request_id: str = created.json()["id"]

    outsider_email: str = _unique_email()
    _create_user_in_db(outsider_email, "student")
    outsider_headers = _auth_headers(_login(auth_client, outsider_email)["access_token"])
    outsider_request = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/change-requests",
        json={"requested_starts_at": requested_time.isoformat()},
        headers=outsider_headers,
    )
    assert outsider_request.status_code == status.HTTP_404_NOT_FOUND
    student_decide = auth_client.post(
        f"{API_V1_PREFIX}/change-requests/{request_id}/decide",
        json={"status": "approved"},
        headers=student_headers,
    )
    assert student_decide.status_code == status.HTTP_403_FORBIDDEN

    head_headers = _auth_headers(_login(auth_client, head_email)["access_token"])
    decided = auth_client.post(
        f"{API_V1_PREFIX}/change-requests/{request_id}/decide",
        json={"status": "approved", "decision_comment": "Согласовано"},
        headers=head_headers,
    )
    assert decided.status_code == status.HTTP_200_OK, decided.text
    assert decided.json()["status"] == "approved"
    assert decided.json()["decided_by"] == str(head_id)
    assert decided.json()["decision_comment"] == "Согласовано"
    lessons_after = _get_lessons(auth_client, admin_headers, group_id)
    moved_lesson = next(item for item in lessons_after if item["id"] == lessons[0]["id"])
    moved_start: datetime = datetime.fromisoformat(moved_lesson["starts_at"].replace("Z", "+00:00"))
    assert moved_start == requested_time
    assert moved_lesson["is_rescheduled"] is True
    history = auth_client.get(
        f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/reschedules",
        headers=student_headers,
    )
    assert history.status_code == status.HTTP_200_OK
    assert len(history.json()) == 1


def test_calendar_role_isolation_and_ical_feed(auth_client: TestClient) -> None:
    """Проверяет календарь по ролям и персональную iCal-подписку с отзывом токена."""
    admin_headers = _admin_headers(auth_client)
    branch_a = _create_branch(auth_client, admin_headers, timezone="UTC")
    branch_b = _create_branch(auth_client, admin_headers, timezone="UTC")
    head_a_id, head_a_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch_a["id"],
        access_level="manage",
    )
    head_b_id, head_b_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch_b["id"],
        access_level="manage",
    )
    course_a, _topics_a = _create_course(
        auth_client,
        admin_headers,
        topics=["Calendar Topic A"],
        allowed_start_times=["18:00"],
    )
    course_b, _topics_b = _create_course(
        auth_client,
        admin_headers,
        topics=["Calendar Topic B"],
        allowed_start_times=["18:00"],
    )
    teacher_a_email: str = _unique_email()
    teacher_a_id: UUID = _create_user_in_db(teacher_a_email, "teacher")
    _add_staff_access(auth_client, admin_headers, branch_a["id"], teacher_a_id)
    teacher_b_email: str = _unique_email()
    teacher_b_id: UUID = _create_user_in_db(teacher_b_email, "teacher")
    _add_staff_access(auth_client, admin_headers, branch_b["id"], teacher_b_id)
    start_date: date = date.today() + timedelta(days=30)
    weekday: int = start_date.isoweekday()
    group_a = _create_group(
        auth_client,
        admin_headers,
        course_a["id"],
        branch_a["id"],
        start_date=start_date,
        academic_head_id=str(head_a_id),
    )
    group_b = _create_group(
        auth_client,
        admin_headers,
        course_b["id"],
        branch_b["id"],
        start_date=start_date,
        academic_head_id=str(head_b_id),
    )
    assert _change_status(auth_client, admin_headers, group_a["id"], "recruiting").status_code == 200
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    enroll = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_a['id']}/students",
        json={"student_id": str(student_id)},
        headers=admin_headers,
    )
    assert enroll.status_code == status.HTTP_201_CREATED
    assert _change_status(auth_client, admin_headers, group_b["id"], "recruiting").status_code == 200
    _assign_teacher(auth_client, admin_headers, group_a["id"], teacher_a_id)
    _assign_teacher(auth_client, admin_headers, group_b["id"], teacher_b_id)

    for group_item in (group_a, group_b):
        slots = _set_slots(
            auth_client,
            admin_headers,
            group_item["id"],
            [{"weekday": weekday, "starts_local_time": "18:00", "format": "offline"}],
        )
        assert slots.status_code == status.HTTP_200_OK
        _activate_group(auth_client, admin_headers, group_item["id"])

    lessons_a = _get_lessons(auth_client, admin_headers, group_a["id"])
    lessons_b = _get_lessons(auth_client, admin_headers, group_b["id"])
    assert len(lessons_a) == 1
    assert len(lessons_b) == 1
    lesson_a_id: str = lessons_a[0]["id"]
    lesson_b_id: str = lessons_b[0]["id"]
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        parent_id,
        student_id,
    )
    calendar_start: str = (date.today() + timedelta(days=1)).isoformat()
    calendar_end: str = (date.today() + timedelta(days=90)).isoformat()
    calendar_url: str = f"{API_V1_PREFIX}/calendar?from={calendar_start}&to={calendar_end}&tz=UTC"
    student_headers = _auth_headers(_login(auth_client, student_email)["access_token"])
    parent_headers = _auth_headers(_login(auth_client, parent_email)["access_token"])
    teacher_a_headers = _auth_headers(_login(auth_client, teacher_a_email)["access_token"])
    teacher_b_headers = _auth_headers(_login(auth_client, teacher_b_email)["access_token"])
    head_a_headers = _auth_headers(_login(auth_client, head_a_email)["access_token"])
    head_b_headers = _auth_headers(_login(auth_client, head_b_email)["access_token"])

    student_calendar = auth_client.get(calendar_url, headers=student_headers)
    assert student_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in student_calendar.json()] == [lesson_a_id]
    parent_calendar = auth_client.get(calendar_url, headers=parent_headers)
    assert parent_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in parent_calendar.json()] == [lesson_a_id]
    teacher_a_calendar = auth_client.get(calendar_url, headers=teacher_a_headers)
    assert teacher_a_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in teacher_a_calendar.json()] == [lesson_a_id]
    teacher_b_calendar = auth_client.get(calendar_url, headers=teacher_b_headers)
    assert teacher_b_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in teacher_b_calendar.json()] == [lesson_b_id]
    head_a_calendar = auth_client.get(calendar_url, headers=head_a_headers)
    assert head_a_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in head_a_calendar.json()] == [lesson_a_id]
    head_b_calendar = auth_client.get(calendar_url, headers=head_b_headers)
    assert head_b_calendar.status_code == status.HTTP_200_OK
    assert [item["id"] for item in head_b_calendar.json()] == [lesson_b_id]
    admin_calendar = auth_client.get(calendar_url, headers=admin_headers)
    assert admin_calendar.status_code == status.HTTP_200_OK
    assert {item["id"] for item in admin_calendar.json()} == {lesson_a_id, lesson_b_id}
    moscow_calendar = auth_client.get(
        f"{API_V1_PREFIX}/calendar?from={calendar_start}&to={calendar_end}&tz=Europe/Moscow",
        headers=student_headers,
    )
    assert moscow_calendar.status_code == status.HTTP_200_OK
    assert moscow_calendar.json()[0]["timezone"] == "Europe/Moscow"
    assert moscow_calendar.json()[0]["starts_at"].endswith("+03:00")

    issued = auth_client.post(f"{API_V1_PREFIX}/calendar/feed-token", headers=student_headers)
    assert issued.status_code == status.HTTP_201_CREATED, issued.text
    feed_token: str = issued.json()["token"]
    feed_path: str = urlparse(issued.json()["feed_url"]).path
    feed_response = auth_client.get(feed_path)
    assert feed_response.status_code == status.HTTP_200_OK, feed_response.text
    assert feed_response.headers["content-type"].startswith("text/calendar")
    parsed_calendar = Calendar.from_ical(feed_response.content)
    events = [component for component in parsed_calendar.walk() if component.name == "VEVENT"]
    assert len(events) == 1
    assert str(events[0].get("uid")) == f"{lesson_a_id}@studyhub"
    assert "Calendar Topic A" in str(events[0].get("summary"))

    new_issued = auth_client.post(f"{API_V1_PREFIX}/calendar/feed-token", headers=student_headers)
    assert new_issued.status_code == status.HTTP_201_CREATED
    old_feed = auth_client.get(feed_path)
    assert old_feed.status_code == status.HTTP_404_NOT_FOUND
    new_feed_path: str = urlparse(new_issued.json()["feed_url"]).path
    assert auth_client.get(new_feed_path).status_code == status.HTTP_200_OK
    revoked = auth_client.delete(f"{API_V1_PREFIX}/calendar/feed-token", headers=student_headers)
    assert revoked.status_code == status.HTTP_204_NO_CONTENT
    assert auth_client.get(new_feed_path).status_code == status.HTTP_404_NOT_FOUND
    invalid_feed = auth_client.get(f"{API_V1_PREFIX}/calendar/feed/{feed_token}-invalid.ics")
    assert invalid_feed.status_code == status.HTTP_404_NOT_FOUND
