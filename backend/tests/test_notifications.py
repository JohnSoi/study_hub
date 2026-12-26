"""
Интеграционные тесты модуля notifications: доставка, предпочтения, напоминания и Telegram.
"""

import asyncio
import json
from datetime import UTC, date, datetime, timedelta
from typing import Any, cast
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient
from redis import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.core import API_V1_PREFIX, hash_password_sync, settings
from app.modules.notifications import NotificationChannel, build_push_data, outbox_services, render_notification
from app.modules.notifications.outbox_services import (
    process_outbox_events,
    schedule_lesson_reminders,
)
from tests.consts import TEST_DATABASE_DSN, TEST_DATABASE_URL, TEST_PASSWORD, TEST_REDIS_URL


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


def _run_session(operation: Any) -> Any:
    """Выполняет асинхронную операцию с отдельным движком БД."""

    async def run() -> Any:
        engine: AsyncEngine = create_async_engine(TEST_DATABASE_URL)
        session_factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)

        try:
            async with session_factory() as session:
                return await operation(session)
        finally:
            await engine.dispose()

    return asyncio.run(run())


def _create_user_in_db(
    email: str,
    role: str,
    *,
    locale: str = "ru",
    has_all_branches: bool = False,
) -> UUID:
    """Создаёт пользователя в тестовой БД."""
    password_hash: str = hash_password_sync(TEST_PASSWORD)
    result: UUID = _db_fetchval(
        "INSERT INTO users (email, password_hash, role, full_name, locale, has_all_branches) "
        "VALUES ($1, $2, $3, 'Тестовый Пользователь', $4, $5) RETURNING id",
        email,
        password_hash,
        role,
        locale,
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
    _create_user_in_db(email, "admin", has_all_branches=True)
    return _headers_for(client, email)


def _create_branch(client: TestClient, headers: dict[str, str]) -> dict[str, Any]:
    """Создаёт тестовый публичный филиал."""
    response = client.post(
        f"{API_V1_PREFIX}/branches",
        json={
            "name": _unique_branch_name(),
            "city": "Москва",
            "timezone": "UTC",
            "currency": "RUB",
            "is_online": False,
            "is_public": True,
        },
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    payload: dict[str, Any] = response.json()
    return payload


def _create_course(client: TestClient, headers: dict[str, str], topics: list[str]) -> dict[str, Any]:
    """Создаёт тестовый курс с темами плана."""
    response = client.post(
        f"{API_V1_PREFIX}/courses",
        json={
            "title": f"Test Course {uuid4().hex[:8]}",
            "slug": _unique_slug(),
            "status": "published",
            "is_public": True,
            "delivery": "offline",
            "lesson_duration_minutes": 60,
            "allowed_start_times": ["18:00"],
        },
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    course: dict[str, Any] = response.json()

    for title in topics:
        plan_response = client.post(
            f"{API_V1_PREFIX}/courses/{course['id']}/plan-items",
            json={"title": title},
            headers=headers,
        )
        assert plan_response.status_code == status.HTTP_201_CREATED, plan_response.text

    return course


def _create_teacher(client: TestClient, admin_headers: dict[str, str], branch_id: str) -> tuple[UUID, str]:
    """Создаёт преподавателя с доступом к филиалу."""
    email: str = _unique_email()
    teacher_id: UUID = _create_user_in_db(email, "teacher")
    access = client.post(
        f"{API_V1_PREFIX}/branches/{branch_id}/staff",
        json={"user_id": str(teacher_id), "access_level": "view"},
        headers=admin_headers,
    )
    assert access.status_code == status.HTTP_201_CREATED, access.text
    return teacher_id, email


def _create_group_with_audience(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    course_id: str,
    branch_id: str,
    teacher_id: UUID,
) -> tuple[dict[str, Any], UUID, str, UUID, str, UUID, str]:
    """Создаёт recruiting-группу с преподавателем, студентом и родителем."""
    start_date: date = date.today() + timedelta(days=30)
    response = client.post(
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
    assert response.status_code == status.HTTP_201_CREATED, response.text
    group: dict[str, Any] = response.json()
    group_id: str = group["id"]
    recruiting = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": "recruiting"},
        headers=admin_headers,
    )
    assert recruiting.status_code == status.HTTP_200_OK, recruiting.text
    assign = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=admin_headers,
    )
    assert assign.status_code == status.HTTP_201_CREATED, assign.text
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    enroll = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/students",
        json={"student_id": str(student_id)},
        headers=admin_headers,
    )
    assert enroll.status_code == status.HTTP_201_CREATED, enroll.text
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        parent_id,
        student_id,
    )
    return group, student_id, student_email, parent_id, parent_email, UUID(str(teacher_id)), ""


def _insert_outbox_event(event_type: str, payload: dict[str, Any]) -> str:
    """Вставляет pending-событие outbox напрямую."""
    event_id: str = _db_fetchval(
        "INSERT INTO outbox_events (event_type, payload) VALUES ($1, $2::jsonb) RETURNING id",
        event_type,
        json.dumps(payload, default=str),
    )
    return str(event_id)


def _fetch_outbox(event_id: str) -> dict[str, Any]:
    """Читает событие outbox по UUID."""
    rows = _db_fetch("SELECT * FROM outbox_events WHERE id = $1", UUID(event_id))
    assert len(rows) == 1
    row: Any = rows[0]
    raw_payload: Any = row["payload"]
    payload: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
    return {
        "status": row["status"],
        "attempts": row["attempts"],
        "available_at": row["available_at"],
        "processed_at": row["processed_at"],
        "last_error": row["last_error"],
        "payload": payload,
    }


def test_preferences_devices_telegram_and_templates(auth_client: TestClient) -> None:
    """Проверяет предпочтения, обязательные уведомления, устройства, Telegram и шаблоны RU/EN."""
    admin_headers = _admin_headers(auth_client)
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    student_headers = _headers_for(auth_client, student_email)
    other_email: str = _unique_email()
    _create_user_in_db(other_email, "student")
    other_headers = _headers_for(auth_client, other_email)
    device_id: str = f"device-{uuid4().hex[:10]}"
    device_response = auth_client.post(
        f"{API_V1_PREFIX}/devices",
        json={
            "device_id": device_id,
            "platform": "android",
            "app_version": "1.0.0",
            "fcm_token": "test-fcm-token",
        },
        headers=student_headers,
    )
    assert device_response.status_code == status.HTTP_201_CREATED, device_response.text
    device_payload: dict[str, Any] = device_response.json()
    assert device_payload["device_id"] == device_id
    assert "fcm_token" not in device_payload
    foreign_device = auth_client.post(
        f"{API_V1_PREFIX}/devices",
        json={"device_id": device_id, "platform": "android"},
        headers=other_headers,
    )
    assert foreign_device.status_code == status.HTTP_409_CONFLICT
    assert foreign_device.json()["error"]["code"] == "device_in_use"
    update_device = auth_client.post(
        f"{API_V1_PREFIX}/devices",
        json={"device_id": device_id, "platform": "android", "fcm_token": "rotated-token"},
        headers=student_headers,
    )
    assert update_device.status_code == status.HTTP_201_CREATED
    devices = auth_client.get(f"{API_V1_PREFIX}/auth/devices", headers=student_headers).json()
    assert [item["device_id"] for item in devices] == [device_id]
    revoke = auth_client.delete(f"{API_V1_PREFIX}/devices/{device_id}", headers=student_headers)
    assert revoke.status_code == status.HTTP_204_NO_CONTENT
    revoked_row = _db_fetch(
        "SELECT revoked_at, fcm_token FROM user_devices WHERE device_id = $1",
        device_id,
    )
    assert revoked_row[0]["revoked_at"] is not None
    assert revoked_row[0]["fcm_token"] is None

    update_prefs = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={
            "items": [
                {"event_type": "lesson.rescheduled", "channel": "push", "enabled": False},
                {"event_type": "lesson.rescheduled", "channel": "email", "enabled": True},
            ]
        },
        headers=student_headers,
    )
    assert update_prefs.status_code == status.HTTP_200_OK, update_prefs.text
    assert {(item["event_type"], item["channel"], item["enabled"]) for item in update_prefs.json()} == {
        ("lesson.rescheduled", "push", False),
        ("lesson.rescheduled", "email", True),
    }
    single_pref = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={"event_type": "lesson.reminder", "channel": "telegram", "enabled": False},
        headers=student_headers,
    )
    assert single_pref.status_code == status.HTTP_200_OK, single_pref.text
    assert len(single_pref.json()) == 3
    fetched_prefs = auth_client.get(f"{API_V1_PREFIX}/notifications/preferences", headers=student_headers)
    assert fetched_prefs.status_code == status.HTTP_200_OK
    assert len(fetched_prefs.json()) == 3
    invalid_event = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={"event_type": "unknown.event", "channel": "push", "enabled": False},
        headers=student_headers,
    )
    assert invalid_event.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert invalid_event.json()["error"]["code"] == "invalid_event_type"
    mandatory = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={"event_type": "invoice.issued", "channel": "email", "enabled": False},
        headers=student_headers,
    )
    assert mandatory.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert mandatory.json()["error"]["code"] == "mandatory_notification"
    invalid_shape = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={"event_type": "lesson.reminder"},
        headers=student_headers,
    )
    assert invalid_shape.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    link_code = auth_client.post(f"{API_V1_PREFIX}/telegram/link-code", headers=student_headers)
    assert link_code.status_code == status.HTTP_201_CREATED, link_code.text
    code: str = link_code.json()["code"]
    assert len(code) == 6
    assert link_code.json()["expires_at"] is not None
    redis_conn: Redis = Redis.from_url(TEST_REDIS_URL, decode_responses=True)
    stored_user: str | None = cast(str | None, redis_conn.get(f"telegram:link:{code}"))
    assert stored_user == str(student_id)
    ttl_value: int = int(cast(int, redis_conn.ttl(f"telegram:link:{code}")))
    assert ttl_value > 0
    redis_conn.close()
    _db_execute(
        "INSERT INTO telegram_links (user_id, chat_id, linked_at) VALUES ($1, $2, now())",
        student_id,
        "123456789",
    )
    unlink = auth_client.delete(f"{API_V1_PREFIX}/telegram/link", headers=student_headers)
    assert unlink.status_code == status.HTTP_204_NO_CONTENT
    active_rows = _db_fetch(
        "SELECT unlinked_at FROM telegram_links WHERE user_id = $1",
        student_id,
    )
    assert all(row["unlinked_at"] is not None for row in active_rows)
    unlink_repeat = auth_client.delete(f"{API_V1_PREFIX}/telegram/link", headers=student_headers)
    assert unlink_repeat.status_code == status.HTTP_204_NO_CONTENT
    anonymous_code = auth_client.post(f"{API_V1_PREFIX}/telegram/link-code")
    assert anonymous_code.status_code == status.HTTP_401_UNAUTHORIZED

    ru_title, ru_body = render_notification("lesson.cancelled", "ru", {"reason": "Праздник"})
    en_title, en_body = render_notification("lesson.cancelled", "en", {"reason": "Holiday"})
    assert ru_title != en_title
    assert "Праздник" in ru_body
    assert "Holiday" in en_body
    fallback_title, fallback_body = render_notification("custom.event", "en", {})
    assert fallback_title
    assert "custom.event" in fallback_body
    assert admin_headers  # админ участвовал в настройке тестовых данных
    assert "Тестовый" not in ru_body


def test_outbox_delivery_preferences_mandatory_retries_and_feed(
    auth_client: TestClient,
    monkeypatch: Any,
) -> None:
    """Проверяет доставку по каналам и предпочтениям, обязательные события, ретраи и ленту."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1"])
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    _group, student_id, student_email, parent_id, parent_email, _tid, _ = _create_group_with_audience(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        teacher_id=teacher_id,
    )
    student_headers = _headers_for(auth_client, student_email)
    parent_email_headers = _headers_for(auth_client, parent_email)
    _db_execute(
        "INSERT INTO user_devices (user_id, platform, device_id, fcm_token, last_seen_at) "
        "VALUES ($1, 'android', $2, 'fcm-student-token', now())",
        student_id,
        f"dev-{uuid4().hex[:8]}",
    )
    _db_execute(
        "INSERT INTO telegram_links (user_id, chat_id, linked_at) VALUES ($1, $2, now())",
        parent_id,
        "987654321",
    )
    group_id: str = _db_fetchval(
        "SELECT g.id FROM groups g JOIN group_students gs ON gs.group_id = g.id WHERE gs.student_id = $1 LIMIT 1",
        student_id,
    )
    student_rotate = auth_client.patch(
        f"{API_V1_PREFIX}/notifications/preferences",
        json={
            "items": [
                {"event_type": "lesson.rescheduled", "channel": "push", "enabled": False},
                {"event_type": "lesson.rescheduled", "channel": "email", "enabled": False},
            ]
        },
        headers=student_headers,
    )
    assert student_rotate.status_code == status.HTTP_200_OK
    event_id: str = _insert_outbox_event(
        "lesson.rescheduled",
        {
            "group_id": group_id,
            "lesson_id": str(uuid4()),
            "starts_at": "2027-02-01T15:00:00+00:00",
        },
    )
    processed: int = _run_session(lambda session: process_outbox_events(session))
    assert processed >= 1
    event_row = _fetch_outbox(event_id)
    assert event_row["status"] == "delivered"
    assert event_row["attempts"] == 1
    assert event_row["processed_at"] is not None
    deliveries: list[dict[str, str]] = event_row["payload"]["deliveries"]
    student_records: dict[str, str] = {
        item["channel"]: item["result"] for item in deliveries if item["user_id"] == str(student_id)
    }
    assert "email" not in student_records or student_records.get("email") == "disabled"
    assert student_records.get("push") == "disabled"
    parent_records: dict[str, str] = {
        item["channel"]: item["result"] for item in deliveries if item["user_id"] == str(parent_id)
    }
    assert parent_records.get("email") == "sent"
    assert parent_records.get("telegram") == "sent"
    teacher_records: dict[str, str] = {
        item["channel"]: item["result"] for item in deliveries if item["user_id"] == str(teacher_id)
    }
    assert teacher_records.get("email") == "sent"

    mandatory_event_id: str = _insert_outbox_event(
        "lesson.cancelled",
        {"group_id": group_id, "lesson_id": str(uuid4()), "reason": "Праздник"},
    )
    _run_session(lambda session: process_outbox_events(session))
    mandatory_event = _fetch_outbox(mandatory_event_id)
    assert mandatory_event["status"] == "delivered"
    mandatory_student: dict[str, str] = {
        item["channel"]: item["result"]
        for item in mandatory_event["payload"]["deliveries"]
        if item["user_id"] == str(student_id)
    }
    assert mandatory_student.get("push") == "sent"
    assert mandatory_student.get("email") == "sent"

    feed = auth_client.get(f"{API_V1_PREFIX}/notifications", headers=student_headers)
    assert feed.status_code == status.HTTP_200_OK, feed.text
    feed_items: list[dict[str, Any]] = feed.json()
    feed_event_ids = {item["id"] for item in feed_items}
    assert mandatory_event_id in feed_event_ids
    mandatory_feed = next(item for item in feed_items if item["id"] == mandatory_event_id)
    assert mandatory_feed["event_type"] == "lesson.cancelled"
    assert mandatory_feed["channels"] == ["push", "email"]
    assert "Праздник" in mandatory_feed["body"] or "Праздник" in mandatory_feed["title"]
    parent_feed = auth_client.get(
        f"{API_V1_PREFIX}/notifications",
        headers=parent_email_headers,
    ).json()
    parent_feed_item = next(item for item in parent_feed if item["id"] == event_id)
    assert parent_feed_item["channels"] == ["email", "telegram"]

    async def failing_email(email: str, subject: str, body: str) -> bool:
        """Имитирует ошибку SMTP-транспорта."""
        raise OSError("smtp_down")

    monkeypatch.setattr(outbox_services, "deliver_email", failing_email)
    monkeypatch.setattr(settings, "notification_max_attempts", 2)
    retry_event_id: str = _insert_outbox_event(
        "lesson.meeting_link_missing",
        {
            "group_id": group_id,
            "teacher_id": str(teacher_id),
            "academic_head_id": None,
        },
    )
    now: datetime = datetime.now(UTC)
    _run_session(lambda session: process_outbox_events(session, now=now))
    first_retry = _fetch_outbox(retry_event_id)
    assert first_retry["status"] == "pending"
    assert first_retry["attempts"] == 1
    assert first_retry["last_error"] == "delivery_failed"
    assert first_retry["available_at"] > now
    too_early: int = _run_session(lambda session: process_outbox_events(session, now=now + timedelta(milliseconds=200)))
    assert too_early == 0
    later: datetime = now + timedelta(seconds=5)
    _run_session(lambda session: process_outbox_events(session, now=later))
    failed_event = _fetch_outbox(retry_event_id)
    assert failed_event["status"] == "failed"
    assert failed_event["attempts"] == 2
    assert failed_event["processed_at"] is not None


def test_lesson_reminder_scheduler(auth_client: TestClient) -> None:
    """Проверяет постановку напоминаний за REMINDER_BEFORE_MINUTES и отсутствие дублей."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2"])
    teacher_id, _teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    start_date: date = date.today() + timedelta(days=30)
    group_response = auth_client.post(
        f"{API_V1_PREFIX}/groups",
        json={
            "course_id": course["id"],
            "branch_id": branch["id"],
            "title": f"test-group-{uuid4().hex[:8]}",
            "start_date": start_date.isoformat(),
            "capacity": 5,
        },
        headers=admin_headers,
    )
    assert group_response.status_code == status.HTTP_201_CREATED
    group_id: str = group_response.json()["id"]
    assert (
        auth_client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/status",
            json={"status": "recruiting"},
            headers=admin_headers,
        ).status_code
        == status.HTTP_200_OK
    )
    assert (
        auth_client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/teachers",
            json={"teacher_id": str(teacher_id), "is_primary": True},
            headers=admin_headers,
        ).status_code
        == status.HTTP_201_CREATED
    )
    assert (
        auth_client.put(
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
        ).status_code
        == status.HTTP_200_OK
    )
    assert (
        auth_client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/status",
            json={"status": "active"},
            headers=admin_headers,
        ).status_code
        == status.HTTP_200_OK
    )
    lessons = auth_client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=admin_headers).json()
    assert len(lessons) == 2
    now: datetime = datetime.now(UTC).replace(microsecond=0)
    soon_start: datetime = now + timedelta(minutes=30)
    far_start: datetime = now + timedelta(minutes=180)
    _db_execute(
        "UPDATE lessons SET starts_at = $2, ends_at = $3 WHERE id = $1",
        UUID(lessons[0]["id"]),
        soon_start,
        soon_start + timedelta(minutes=60),
    )
    _db_execute(
        "UPDATE lessons SET starts_at = $2, ends_at = $3 WHERE id = $1",
        UUID(lessons[1]["id"]),
        far_start,
        far_start + timedelta(minutes=60),
    )
    created: int = _run_session(lambda session: schedule_lesson_reminders(session, now=now))
    assert created == 1
    reminder_rows = _db_fetch(
        "SELECT payload FROM outbox_events WHERE event_type = 'lesson.reminder' AND payload->>'group_id' = $1",
        group_id,
    )
    reminder_lesson_ids: set[str] = set()

    for row in reminder_rows:
        raw_payload: Any = row["payload"]
        parsed: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
        reminder_lesson_ids.add(str(parsed["lesson_id"]))

    assert lessons[0]["id"] in reminder_lesson_ids
    assert lessons[1]["id"] not in reminder_lesson_ids
    repeat: int = _run_session(lambda session: schedule_lesson_reminders(session, now=now))
    assert repeat == 0


def test_build_push_data_extracts_safe_transition_fields() -> None:
    assert build_push_data("lesson.reminder", {"lesson_id": "lesson-1", "group_id": "group-1"}) == {
        "type": "lesson.reminder",
        "entity_id": "lesson-1",
    }
    assert build_push_data("assignment.graded", {"assignment_id": "assignment-1", "student_id": "student-1"}) == {
        "type": "assignment.graded",
        "entity_id": "assignment-1",
    }
    assert build_push_data("subscription.exhausted", {"subscription_id": None, "student_id": "student-1"}) == {
        "type": "subscription.exhausted",
        "entity_id": "student-1",
    }
    assert build_push_data("unknown.event", {"lesson_id": "lesson-1"}) == {"type": "unknown.event"}


def test_deliver_channel_passes_push_data(monkeypatch: Any) -> None:
    captured: dict[str, Any] = {}

    async def fake_deliver_push(
        tokens: list[str],
        title: str,
        body: str,
        data: dict[str, str] | None = None,
    ) -> bool:
        captured["tokens"] = tokens
        captured["title"] = title
        captured["body"] = body
        captured["data"] = data
        return True

    monkeypatch.setattr(outbox_services, "deliver_push", fake_deliver_push)
    push_data: dict[str, str] = {"type": "lesson.reminder", "entity_id": "lesson-1"}
    result: str = asyncio.run(
        outbox_services.deliver_channel(
            NotificationChannel.PUSH,
            cast(Any, None),
            "Тема",
            "Текст",
            ["fcm-token"],
            None,
            push_data,
        )
    )

    assert result == "sent"
    assert captured["tokens"] == ["fcm-token"]
    assert captured["data"] == push_data
