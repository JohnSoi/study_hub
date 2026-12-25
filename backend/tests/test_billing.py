"""
Интеграционные тесты модуля billing: счета, платежи, абонементы, списания и долги.
"""

import asyncio
import json
from datetime import UTC, date, datetime, timedelta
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


def _create_director(client: TestClient, admin_headers: dict[str, str], branch_id: str) -> tuple[UUID, str]:
    """Создаёт директора филиала через `/admin/users`."""
    email: str = _unique_email()
    response = client.post(
        f"{API_V1_PREFIX}/admin/users",
        json={
            "email": email,
            "password": TEST_PASSWORD,
            "full_name": "Директор Тестовый",
            "role": "director",
            "branch_id": branch_id,
            "access_level": "manage",
        },
        headers=admin_headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    return UUID(response.json()["id"]), email


def _create_course(client: TestClient, headers: dict[str, str], topics: list[str]) -> dict[str, Any]:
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

    for title in topics:
        plan_response = client.post(
            f"{API_V1_PREFIX}/courses/{course['id']}/plan-items",
            json={"title": title},
            headers=headers,
        )
        assert plan_response.status_code == status.HTTP_201_CREATED, plan_response.text

    return course


def _create_plan(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    lessons_count: int,
    price_minor: int = 100000,
) -> dict[str, Any]:
    """Создаёт тариф курса для филиала."""
    response = client.post(
        f"{API_V1_PREFIX}/courses/{course_id}/subscription-plans",
        json={"branch_id": branch_id, "lessons_count": lessons_count, "price_minor": price_minor},
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    plan: dict[str, Any] = response.json()
    return plan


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


def _create_active_group_with_lessons(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    course_id: str,
    branch_id: str,
    teacher_id: UUID,
    student_ids: list[UUID],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Создаёт активную группу с зачисленными студентами и занятиями."""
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
    lessons_response = client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=admin_headers)
    assert lessons_response.status_code == status.HTTP_200_OK, lessons_response.text
    lessons: list[dict[str, Any]] = lessons_response.json()
    return group, lessons


def _issue_invoice(
    client: TestClient,
    headers: dict[str, str],
    *,
    student_id: UUID,
    plan_id: str,
    due_at: datetime | None = None,
) -> dict[str, Any]:
    """Выставляет счёт студенту через API."""
    due: datetime = due_at if due_at is not None else datetime.now(UTC) + timedelta(days=7)
    response = client.post(
        f"{API_V1_PREFIX}/invoices",
        json={"student_id": str(student_id), "subscription_plan_id": plan_id, "due_at": due.isoformat()},
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    invoice: dict[str, Any] = response.json()
    return invoice


def _pay_invoice(
    client: TestClient,
    headers: dict[str, str],
    invoice_id: str,
    amount_minor: int,
    *,
    idempotency_key: str | None = None,
    method: str = "card_terminal",
) -> Any:
    """Отправляет платёж по счёту."""
    request_headers: dict[str, str] = dict(headers)

    if idempotency_key is not None:
        request_headers["Idempotency-Key"] = idempotency_key

    return client.post(
        f"{API_V1_PREFIX}/invoices/{invoice_id}/payments",
        json={"amount_minor": amount_minor, "method": method},
        headers=request_headers,
    )


def _fetch_group_events(group_id: str) -> list[dict[str, Any]]:
    """Читает outbox-события, связанные с группой."""
    rows = _db_fetch("SELECT event_type, payload FROM outbox_events WHERE payload->>'group_id' = $1", group_id)
    events: list[dict[str, Any]] = []

    for row in rows:
        raw_payload: Any = row["payload"]
        parsed_payload: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
        events.append({"event_type": row["event_type"], "payload": parsed_payload})

    return events


def _fetch_event_types() -> list[str]:
    """Возвращает типы всех записанных outbox-событий."""
    rows = _db_fetch("SELECT event_type FROM outbox_events")
    return [str(row["event_type"]) for row in rows]


def _mark_lesson_held(client: TestClient, headers: dict[str, str], lesson_id: str) -> None:
    """Отмечает занятие проведённым."""
    response = client.post(f"{API_V1_PREFIX}/lessons/{lesson_id}/held", headers=headers)
    assert response.status_code == status.HTTP_200_OK, response.text


def _put_attendance(
    client: TestClient,
    headers: dict[str, str],
    lesson_id: str,
    student_id: str,
    attendance_status: str,
) -> dict[str, Any]:
    """Отправляет отметку посещаемости одного студента."""
    response = client.put(
        f"{API_V1_PREFIX}/lessons/{lesson_id}/attendance",
        json={"items": [{"student_id": student_id, "status": attendance_status}]},
        headers=headers,
    )
    assert response.status_code == status.HTTP_200_OK, response.text
    records: list[dict[str, Any]] = response.json()
    return next(item for item in records if item["student_id"] == student_id)


def test_invoices_payments_idempotency_cancel_and_refund(auth_client: TestClient) -> None:
    """Проверяет счета, частичные платежи, идемпотентность, отмену, возврат и доступы."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    _director_id, director_email = _create_director(auth_client, admin_headers, branch["id"])
    director_headers = _headers_for(auth_client, director_email)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1"])
    plan = _create_plan(auth_client, admin_headers, course["id"], branch["id"], lessons_count=4, price_minor=100000)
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
    student_headers = _headers_for(auth_client, student_email)
    outsider_headers = _headers_for(auth_client, outsider_email)
    parent_headers = _headers_for(auth_client, parent_email)
    teacher_headers = _headers_for(auth_client, teacher_email)

    forbidden_create = auth_client.post(
        f"{API_V1_PREFIX}/invoices",
        json={
            "student_id": str(student_id),
            "subscription_plan_id": plan["id"],
            "due_at": (datetime.now(UTC) + timedelta(days=3)).isoformat(),
        },
        headers=teacher_headers,
    )
    assert forbidden_create.status_code == status.HTTP_403_FORBIDDEN
    invoice = _issue_invoice(auth_client, director_headers, student_id=student_id, plan_id=plan["id"])
    invoice_id: str = invoice["id"]
    assert invoice["status"] == "unpaid"
    assert invoice["amount_minor"] == 100000
    assert invoice["currency"] == "RUB"
    assert invoice["paid_amount_minor"] == 0
    assert "invoice.issued" in _fetch_event_types()

    student_invoices = auth_client.get(f"{API_V1_PREFIX}/invoices", headers=student_headers)
    assert student_invoices.status_code == status.HTTP_200_OK
    assert [item["id"] for item in student_invoices.json()] == [invoice_id]
    parent_invoices = auth_client.get(f"{API_V1_PREFIX}/invoices", headers=parent_headers)
    assert [item["id"] for item in parent_invoices.json()] == [invoice_id]
    outsider_invoices = auth_client.get(f"{API_V1_PREFIX}/invoices", headers=outsider_headers)
    assert outsider_invoices.status_code == status.HTTP_200_OK
    assert outsider_invoices.json() == []
    director_invoices = auth_client.get(
        f"{API_V1_PREFIX}/invoices?student_id={student_id}",
        headers=director_headers,
    )
    assert director_invoices.status_code == status.HTTP_200_OK
    assert [item["id"] for item in director_invoices.json()] == [invoice_id]

    student_create = auth_client.post(
        f"{API_V1_PREFIX}/invoices",
        json={
            "student_id": str(student_id),
            "subscription_plan_id": plan["id"],
            "due_at": (datetime.now(UTC) + timedelta(days=3)).isoformat(),
        },
        headers=student_headers,
    )
    assert student_create.status_code == status.HTTP_403_FORBIDDEN
    part_one = _pay_invoice(
        auth_client,
        director_headers,
        invoice_id,
        40000,
        idempotency_key="pay-mobile-1",
    )
    assert part_one.status_code == status.HTTP_201_CREATED, part_one.text
    assert part_one.json()["invoice_status"] == "unpaid"
    part_one_repeat = _pay_invoice(
        auth_client,
        director_headers,
        invoice_id,
        40000,
        idempotency_key="pay-mobile-1",
    )
    assert part_one_repeat.status_code == status.HTTP_201_CREATED
    assert part_one_repeat.json()["id"] == part_one.json()["id"]
    payment_rows = _db_fetch("SELECT count(*) AS count FROM payments WHERE invoice_id = $1", UUID(invoice_id))
    assert int(payment_rows[0]["count"]) == 1
    zero_payment = _pay_invoice(auth_client, director_headers, invoice_id, 0)
    assert zero_payment.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    overpay = _pay_invoice(auth_client, director_headers, invoice_id, 70000)
    assert overpay.status_code == status.HTTP_201_CREATED, overpay.text
    assert overpay.json()["invoice_status"] == "paid"
    invoice_after_paid = auth_client.get(
        f"{API_V1_PREFIX}/invoices?student_id={student_id}",
        headers=director_headers,
    ).json()[0]
    assert invoice_after_paid["status"] == "paid"
    assert invoice_after_paid["paid_amount_minor"] == 110000
    assert invoice_after_paid["paid_at"] is not None
    cancel_paid = auth_client.post(f"{API_V1_PREFIX}/invoices/{invoice_id}/cancel", headers=director_headers)
    assert cancel_paid.status_code == status.HTTP_409_CONFLICT
    assert cancel_paid.json()["error"]["code"] == "invoice_not_cancellable"
    paid_more = _pay_invoice(auth_client, director_headers, invoice_id, 1000)
    assert paid_more.status_code == status.HTTP_409_CONFLICT
    assert paid_more.json()["error"]["code"] == "invoice_already_paid"
    assert "payment.received" in _fetch_event_types()

    subscriptions_response = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=student_headers,
    )
    assert subscriptions_response.status_code == status.HTTP_200_OK
    subscriptions: list[dict[str, Any]] = subscriptions_response.json()
    assert len(subscriptions) == 1
    subscription_id: str = subscriptions[0]["id"]
    assert subscriptions[0]["lessons_total"] == 4
    assert subscriptions[0]["lessons_used"] == 0
    assert subscriptions[0]["status"] == "active"
    parent_subscriptions = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=parent_headers,
    )
    assert parent_subscriptions.status_code == status.HTTP_200_OK
    assert len(parent_subscriptions.json()) == 1
    outsider_subscriptions = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=outsider_headers,
    )
    assert outsider_subscriptions.status_code == status.HTTP_404_NOT_FOUND
    outsider_ledger = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=outsider_headers,
    )
    assert outsider_ledger.status_code == status.HTTP_404_NOT_FOUND

    no_main_access = auth_client.post(
        f"{API_V1_PREFIX}/subscriptions/{subscription_id}/adjust",
        json={"lessons_delta": -1},
        headers=teacher_headers,
    )
    assert no_main_access.status_code == status.HTTP_403_FORBIDDEN
    adjust_zero = auth_client.post(
        f"{API_V1_PREFIX}/subscriptions/{subscription_id}/adjust",
        json={"lessons_delta": 0},
        headers=director_headers,
    )
    assert adjust_zero.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    adjust_too_far = auth_client.post(
        f"{API_V1_PREFIX}/subscriptions/{subscription_id}/adjust",
        json={"lessons_delta": -1},
        headers=director_headers,
    )
    assert adjust_too_far.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert adjust_too_far.json()["error"]["code"] == "invalid_lessons_delta"
    adjust_ok = auth_client.post(
        f"{API_V1_PREFIX}/subscriptions/{subscription_id}/adjust",
        json={"lessons_delta": 1, "reason": "Ручная проверка"},
        headers=director_headers,
    )
    assert adjust_ok.status_code == status.HTTP_200_OK, adjust_ok.text
    assert adjust_ok.json()["lessons_used"] == 1
    assert adjust_ok.json()["lessons_remaining"] == 3
    ledger_response = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=student_headers,
    )
    assert ledger_response.status_code == status.HTTP_200_OK
    assert len(ledger_response.json()) == 1
    assert ledger_response.json()[0]["type"] == "adjustment"
    assert ledger_response.json()[0]["lessons_delta"] == 1
    assert ledger_response.json()[0]["reference"] == "Ручная проверка"

    refund_exceeds = _pay_invoice(auth_client, director_headers, invoice_id, -200000)
    assert refund_exceeds.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert refund_exceeds.json()["error"]["code"] == "refund_exceeds_paid"
    refund = _pay_invoice(auth_client, director_headers, invoice_id, -110000, idempotency_key="refund-1")
    assert refund.status_code == status.HTTP_201_CREATED, refund.text
    assert refund.json()["amount_minor"] == -110000
    assert refund.json()["invoice_status"] == "refunded"
    refunded_invoice = auth_client.get(
        f"{API_V1_PREFIX}/invoices?status=refunded",
        headers=director_headers,
    )
    assert refunded_invoice.status_code == status.HTTP_200_OK
    assert [item["id"] for item in refunded_invoice.json()] == [invoice_id]
    after_refund_subs = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=director_headers,
    ).json()
    assert after_refund_subs[0]["status"] == "cancelled"
    ledger_after_refund = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=director_headers,
    ).json()
    assert len(ledger_after_refund) == 2
    assert ledger_after_refund[0]["type"] == "refund"
    assert ledger_after_refund[0]["lessons_delta"] == -1

    unpaid = _issue_invoice(auth_client, director_headers, student_id=student_id, plan_id=plan["id"])
    cancel_unpaid = auth_client.post(f"{API_V1_PREFIX}/invoices/{unpaid['id']}/cancel", headers=director_headers)
    assert cancel_unpaid.status_code == status.HTTP_200_OK
    assert cancel_unpaid.json()["status"] == "cancelled"
    pay_cancelled = _pay_invoice(auth_client, director_headers, unpaid["id"], 100000)
    assert pay_cancelled.status_code == status.HTTP_409_CONFLICT
    assert pay_cancelled.json()["error"]["code"] == "invoice_not_payable"


def test_attendance_charging_compensation_low_exhausted_and_debts(auth_client: TestClient) -> None:
    """Проверяет списания при отметках, компенсации, события абонемента и отчёт по долгам."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    director_id, director_email = _create_director(auth_client, admin_headers, branch["id"])
    director_headers = _headers_for(auth_client, director_email)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2", "Topic 3", "Topic 4"])
    plan = _create_plan(auth_client, admin_headers, course["id"], branch["id"], lessons_count=3, price_minor=90000)
    teacher_id, teacher_email = _create_teacher(auth_client, admin_headers, branch["id"])
    teacher_headers = _headers_for(auth_client, teacher_email)
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    no_sub_email: str = _unique_email()
    no_sub_id: UUID = _create_user_in_db(no_sub_email, "student")
    group, lessons = _create_active_group_with_lessons(
        auth_client,
        admin_headers,
        course_id=course["id"],
        branch_id=branch["id"],
        teacher_id=teacher_id,
        student_ids=[student_id, no_sub_id],
    )
    assert len(lessons) == 4
    invoice = _issue_invoice(auth_client, director_headers, student_id=student_id, plan_id=plan["id"])
    paid = _pay_invoice(auth_client, director_headers, invoice["id"], 90000)
    assert paid.status_code == status.HTTP_201_CREATED, paid.text
    assert paid.json()["invoice_status"] == "paid"

    for lesson in lessons[:3]:
        _mark_lesson_held(auth_client, teacher_headers, lesson["id"])

    _mark_lesson_held(auth_client, teacher_headers, lessons[3]["id"])

    first = _put_attendance(auth_client, teacher_headers, lessons[0]["id"], str(student_id), "present")
    assert first["charged"] is True
    subscriptions = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=director_headers,
    ).json()
    subscription_id: str = subscriptions[0]["id"]
    assert subscriptions[0]["lessons_used"] == 1
    assert subscriptions[0]["lessons_remaining"] == 2
    events_after_first = _fetch_group_events(group["id"])
    assert [event["event_type"] for event in events_after_first].count("subscription.low") == 1
    ledger_first = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=director_headers,
    ).json()
    assert len(ledger_first) == 1
    assert ledger_first[0]["type"] == "attendance_charge"
    assert ledger_first[0]["lessons_delta"] == 1
    assert ledger_first[0]["reference"] == f"attendance:{first['id']}"
    repeat = _put_attendance(auth_client, teacher_headers, lessons[0]["id"], str(student_id), "present")
    assert repeat["charged"] is True
    ledger_repeat = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=director_headers,
    ).json()
    assert len(ledger_repeat) == 1
    corrected = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{first['id']}/correct",
        json={"status": "excused", "comment": "Уважительная причина"},
        headers=teacher_headers,
    )
    assert corrected.status_code == status.HTTP_200_OK, corrected.text
    assert corrected.json()["charged"] is False
    subscription_after_excused = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=director_headers,
    ).json()[0]
    assert subscription_after_excused["lessons_used"] == 0
    ledger_after_excused = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=director_headers,
    ).json()
    assert len(ledger_after_excused) == 2
    assert ledger_after_excused[0]["type"] == "adjustment"
    assert ledger_after_excused[0]["lessons_delta"] == -1
    back_to_present = auth_client.post(
        f"{API_V1_PREFIX}/attendance/{first['id']}/correct",
        json={"status": "present", "comment": "Вернули"},
        headers=teacher_headers,
    )
    assert back_to_present.status_code == status.HTTP_200_OK, back_to_present.text
    assert back_to_present.json()["charged"] is True
    ledger_after_return = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/ledger",
        headers=director_headers,
    ).json()
    assert len(ledger_after_return) == 3
    assert ledger_after_return[0]["lessons_delta"] == 1
    assert ledger_after_return[0]["type"] == "adjustment"
    charge_rows = _db_fetch(
        "SELECT count(*) AS count FROM subscription_ledger WHERE type = 'attendance_charge' AND reference = $1",
        f"attendance:{first['id']}",
    )
    assert int(charge_rows[0]["count"]) == 1

    second = _put_attendance(auth_client, teacher_headers, lessons[1]["id"], str(student_id), "late")
    assert second["charged"] is True
    events_after_second = _fetch_group_events(group["id"])
    assert [event["event_type"] for event in events_after_second].count("subscription.low") == 2
    third = _put_attendance(auth_client, teacher_headers, lessons[2]["id"], str(student_id), "absent")
    assert third["charged"] is True
    subscription_exhausted = auth_client.get(
        f"{API_V1_PREFIX}/students/{student_id}/subscriptions",
        headers=director_headers,
    ).json()[0]
    assert subscription_exhausted["lessons_used"] == 3
    assert subscription_exhausted["status"] == "exhausted"
    events_after_third = _fetch_group_events(group["id"])
    assert any(
        event["event_type"] == "subscription.exhausted" and event["payload"].get("subscription_id") == subscription_id
        for event in events_after_third
    )
    fourth = _put_attendance(auth_client, teacher_headers, lessons[3]["id"], str(student_id), "present")
    assert fourth["charged"] is False
    no_sub_mark = _put_attendance(auth_client, teacher_headers, lessons[0]["id"], str(no_sub_id), "absent")
    assert no_sub_mark["charged"] is False
    events_uncharged = _fetch_group_events(group["id"])
    uncharged_exhausted = [
        event
        for event in events_uncharged
        if event["event_type"] == "subscription.exhausted"
        and event["payload"].get("attendance_id") == no_sub_mark["id"]
    ]
    assert len(uncharged_exhausted) == 1
    ledger_no_sub = _db_fetch(
        "SELECT count(*) AS count FROM subscription_ledger WHERE reference = $1",
        f"attendance:{no_sub_mark['id']}",
    )
    assert int(ledger_no_sub[0]["count"]) == 0

    overdue_invoice = _issue_invoice(
        auth_client,
        director_headers,
        student_id=no_sub_id,
        plan_id=plan["id"],
        due_at=datetime.now(UTC) - timedelta(days=3),
    )
    debts_before_feature = auth_client.get(f"{API_V1_PREFIX}/reports/debts", headers=director_headers)
    assert debts_before_feature.status_code == status.HTTP_200_OK, debts_before_feature.text
    branch_debt = next(item for item in debts_before_feature.json() if item["branch_id"] == branch["id"])
    assert branch_debt["overdue_invoices_count"] == 1
    assert branch_debt["overdue_amount_minor"] == 90000
    assert branch_debt["uncharged_attendances_count"] == 0
    assert branch_debt["debt_on_uncharged_attendance_enabled"] is False
    feature_response = auth_client.put(
        f"{API_V1_PREFIX}/branches/{branch['id']}/features/debt_on_uncharged_attendance",
        json={"enabled": True},
        headers=director_headers,
    )
    assert feature_response.status_code == status.HTTP_200_OK, feature_response.text
    debts_after_feature = auth_client.get(
        f"{API_V1_PREFIX}/reports/debts?branch_id={branch['id']}",
        headers=director_headers,
    )
    assert debts_after_feature.status_code == status.HTTP_200_OK
    assert len(debts_after_feature.json()) == 1
    enabled_debt = debts_after_feature.json()[0]
    assert enabled_debt["debt_on_uncharged_attendance_enabled"] is True
    assert enabled_debt["uncharged_attendances_count"] == 2
    assert enabled_debt["overdue_invoices_count"] == 1
    teacher_debts = auth_client.get(f"{API_V1_PREFIX}/reports/debts", headers=teacher_headers)
    assert teacher_debts.status_code == status.HTTP_403_FORBIDDEN

    paid_overdue = _pay_invoice(auth_client, director_headers, overdue_invoice["id"], 90000)
    assert paid_overdue.status_code == status.HTTP_201_CREATED
    debts_after_payment = auth_client.get(
        f"{API_V1_PREFIX}/reports/debts?branch_id={branch['id']}",
        headers=admin_headers,
    ).json()[0]
    assert debts_after_payment["overdue_invoices_count"] == 0
    assert debts_after_payment["overdue_amount_minor"] == 0
    assert director_id  # директор участвовал в проверках
