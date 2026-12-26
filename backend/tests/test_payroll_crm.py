"""
Интеграционные тесты модулей compensation и crm: ставки, начисления, лиды и периоды.
"""

import asyncio
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.core import API_V1_PREFIX, hash_password_sync
from app.modules.compensation import process_retention_bonuses
from app.modules.compensation.utils import apply_rate_coefficient
from app.modules.crm import anonymize_expired_leads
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


def _run_session_operation(operation: Any) -> Any:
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


def _create_plan(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    lessons_count: int = 4,
    price_minor: int = 200000,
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


def _create_group(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    start_date: date | None = None,
) -> dict[str, Any]:
    """Создаёт группу в статусе `recruiting`."""
    start: date = start_date if start_date is not None else date.today() + timedelta(days=30)
    response = client.post(
        f"{API_V1_PREFIX}/groups",
        json={
            "course_id": course_id,
            "branch_id": branch_id,
            "title": f"test-group-{uuid4().hex[:8]}",
            "start_date": start.isoformat(),
            "capacity": 10,
        },
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED, response.text
    group: dict[str, Any] = response.json()
    recruiting = client.post(
        f"{API_V1_PREFIX}/groups/{group['id']}/status",
        json={"status": "recruiting"},
        headers=headers,
    )
    assert recruiting.status_code == status.HTTP_200_OK, recruiting.text
    return group


def _create_teacher_with_access(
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


def _activate_group_for_teacher(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    group_id: str,
    teacher_id: UUID,
    start_date: date,
) -> list[dict[str, Any]]:
    """Назначает преподавателя, задаёт слот и активирует группу."""
    assign = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=admin_headers,
    )
    assert assign.status_code == status.HTTP_201_CREATED, assign.text
    slots = client.put(
        f"{API_V1_PREFIX}/groups/{group_id}/schedule-slots",
        json={"slots": [{"weekday": start_date.isoweekday(), "starts_local_time": "18:00", "format": "offline"}]},
        headers=admin_headers,
    )
    assert slots.status_code == status.HTTP_200_OK, slots.text
    active = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": "active"},
        headers=admin_headers,
    )
    assert active.status_code == status.HTTP_200_OK, active.text
    lessons = client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=admin_headers)
    assert lessons.status_code == status.HTTP_200_OK, lessons.text
    payload: list[dict[str, Any]] = lessons.json()
    return payload


def test_teacher_rates_and_lesson_accruals_with_coefficient(auth_client: TestClient) -> None:
    """Проверяет ставки преподавателей, приоритет курс → база, коэффициент и начисления."""
    assert apply_rate_coefficient(10005, Decimal("0.50")) == 5002
    assert apply_rate_coefficient(10003, Decimal("0.50")) == 5002
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    director_id, director_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="director",
        branch_id=branch["id"],
    )
    director_headers = _headers_for(auth_client, director_email)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2", "Topic 3"])
    plan = _create_plan(auth_client, admin_headers, course["id"], branch["id"])
    assert plan["lessons_count"] == 4
    teacher_id, teacher_email = _create_teacher_with_access(auth_client, admin_headers, branch["id"])
    other_teacher_id, other_teacher_email = _create_teacher_with_access(
        auth_client,
        admin_headers,
        branch["id"],
    )
    teacher_headers = _headers_for(auth_client, teacher_email)
    other_teacher_headers = _headers_for(auth_client, other_teacher_email)
    base_rate = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rates",
        json={"amount_minor": 5000, "currency": "rub"},
        headers=admin_headers,
    )
    assert base_rate.status_code == status.HTTP_201_CREATED, base_rate.text
    assert base_rate.json()["currency"] == "RUB"
    assert base_rate.json()["course_id"] is None
    course_rate = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rates",
        json={"course_id": course["id"], "amount_minor": 10000, "currency": "RUB"},
        headers=admin_headers,
    )
    assert course_rate.status_code == status.HTTP_201_CREATED, course_rate.text
    direct_teacher_post = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rates",
        json={"amount_minor": 99999},
        headers=teacher_headers,
    )
    assert direct_teacher_post.status_code == status.HTTP_403_FORBIDDEN
    bad_currency = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rates",
        json={"amount_minor": 1000, "currency": "12"},
        headers=admin_headers,
    )
    assert bad_currency.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    own_rates = auth_client.get(f"{API_V1_PREFIX}/teachers/{teacher_id}/rates", headers=teacher_headers)
    assert own_rates.status_code == status.HTTP_200_OK
    assert len(own_rates.json()) == 2
    other_rates = auth_client.get(f"{API_V1_PREFIX}/teachers/{teacher_id}/rates", headers=other_teacher_headers)
    assert other_rates.status_code == status.HTTP_404_NOT_FOUND
    director_rates = auth_client.get(f"{API_V1_PREFIX}/teachers/{teacher_id}/rates", headers=director_headers)
    assert director_rates.status_code == status.HTTP_200_OK
    assert len(director_rates.json()) == 2

    start_date: date = date.today() + timedelta(days=30)
    group = _create_group(auth_client, admin_headers, course["id"], branch["id"], start_date=start_date)
    coefficient = auth_client.patch(
        f"{API_V1_PREFIX}/groups/{group['id']}/rate-coefficient",
        json={"rate_coefficient": "0.70"},
        headers=admin_headers,
    )
    assert coefficient.status_code == status.HTTP_200_OK
    lessons = _activate_group_for_teacher(
        auth_client,
        admin_headers,
        group_id=group["id"],
        teacher_id=teacher_id,
        start_date=start_date,
    )
    held_first = auth_client.post(f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/held", headers=admin_headers)
    assert held_first.status_code == status.HTTP_200_OK, held_first.text
    held_second = auth_client.post(f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/held", headers=admin_headers)
    assert held_second.status_code == status.HTTP_200_OK, held_second.text
    accruals = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=admin_headers)
    assert accruals.status_code == status.HTTP_200_OK, accruals.text
    accrual_list: list[dict[str, Any]] = accruals.json()
    assert len(accrual_list) == 2
    assert all(item["recipient_type"] == "teacher" for item in accrual_list)
    assert all(item["recipient_id"] == str(teacher_id) for item in accrual_list)
    assert {item["source_type"] for item in accrual_list} == {"lesson"}
    assert {item["amount_minor"] for item in accrual_list} == {7000}
    assert all(item["currency"] == "RUB" for item in accrual_list)
    assert all(item["payroll_period_id"] is not None for item in accrual_list)
    own_accruals = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=teacher_headers)
    assert own_accruals.status_code == status.HTTP_200_OK
    assert len(own_accruals.json()) == 2
    other_accruals = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=other_teacher_headers)
    assert other_accruals.status_code == status.HTTP_200_OK
    assert other_accruals.json() == []
    periods = auth_client.get(f"{API_V1_PREFIX}/payroll/periods", headers=director_headers)
    assert periods.status_code == status.HTTP_200_OK
    assert len(periods.json()) >= 1
    assert all(item["status"] == "open" for item in periods.json())
    assert director_id  # директор участвовал в проверках


def test_leads_accept_accruals_refund_retention_periods_and_export(auth_client: TestClient) -> None:
    """Проверяет лиды, принятие с зачислением и счётом, начисления менеджера, возврат, удержание и ведомость."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    director_id, director_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="director",
        branch_id=branch["id"],
    )
    director_headers = _headers_for(auth_client, director_email)
    manager_id, manager_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        branch_id=branch["id"],
        access_level="view",
    )
    manager_headers = _headers_for(auth_client, manager_email)
    outsider_manager_id, outsider_manager_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        access_level="view",
    )
    outsider_manager_headers = _headers_for(auth_client, outsider_manager_email)
    course = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2"])
    _create_plan(auth_client, admin_headers, course["id"], branch["id"], lessons_count=4, price_minor=200000)
    group = _create_group(auth_client, admin_headers, course["id"], branch["id"])
    rule_response = auth_client.post(
        f"{API_V1_PREFIX}/manager-rules",
        json={
            "manager_id": str(manager_id),
            "branch_id": branch["id"],
            "fixed_per_accepted_minor": 100000,
            "percent_first_payment_bp": 500,
            "retention_bonus_minor": 50000,
            "retention_months": 0,
        },
        headers=admin_headers,
    )
    assert rule_response.status_code == status.HTTP_201_CREATED, rule_response.text
    director_create_rule = auth_client.post(
        f"{API_V1_PREFIX}/manager-rules",
        json={"manager_id": str(manager_id), "branch_id": branch["id"]},
        headers=director_headers,
    )
    assert director_create_rule.status_code == status.HTTP_403_FORBIDDEN
    manager_rules = auth_client.get(f"{API_V1_PREFIX}/manager-rules", headers=manager_headers)
    assert manager_rules.status_code == status.HTTP_200_OK
    assert len(manager_rules.json()) == 1
    outsider_rules = auth_client.get(f"{API_V1_PREFIX}/manager-rules", headers=outsider_manager_headers)
    assert outsider_rules.status_code == status.HTTP_200_OK
    assert outsider_rules.json() == []

    lead_email: str = _unique_email()
    phone: str = "+79001234567"
    lead_response = auth_client.post(
        f"{API_V1_PREFIX}/leads",
        json={
            "name": "Иван Лид",
            "phone": phone,
            "email": lead_email,
            "branch_id": branch["id"],
            "course_id": course["id"],
            "source": "manager",
        },
        headers=director_headers,
    )
    assert lead_response.status_code == status.HTTP_201_CREATED, lead_response.text
    lead: dict[str, Any] = lead_response.json()
    lead_id: str = lead["id"]
    assert lead["phone"] == phone
    assert lead["status"] == "new"
    assert lead["assigned_manager_id"] == str(manager_id)
    stored_phone = _db_fetch("SELECT phone FROM leads WHERE id = $1", UUID(lead_id))
    assert stored_phone[0]["phone"] != phone
    assert stored_phone[0]["phone"]
    manager_leads = auth_client.get(f"{API_V1_PREFIX}/leads", headers=manager_headers)
    assert manager_leads.status_code == status.HTTP_200_OK
    assert [item["id"] for item in manager_leads.json()] == [lead_id]
    outsider_leads = auth_client.get(f"{API_V1_PREFIX}/leads", headers=outsider_manager_headers)
    assert outsider_leads.status_code == status.HTTP_200_OK
    assert outsider_leads.json() == []
    outsider_get = auth_client.get(f"{API_V1_PREFIX}/leads/{lead_id}", headers=outsider_manager_headers)
    assert outsider_get.status_code == status.HTTP_404_NOT_FOUND
    manager_patch = auth_client.patch(
        f"{API_V1_PREFIX}/leads/{lead_id}",
        json={"comment": "Созвонились", "status": "contacted"},
        headers=manager_headers,
    )
    assert manager_patch.status_code == status.HTTP_200_OK, manager_patch.text
    assert manager_patch.json()["status"] == "contacted"
    manager_patch_name = auth_client.patch(
        f"{API_V1_PREFIX}/leads/{lead_id}",
        json={"name": "Другое имя"},
        headers=manager_headers,
    )
    assert manager_patch_name.status_code == status.HTTP_403_FORBIDDEN
    patch_accepted = auth_client.patch(
        f"{API_V1_PREFIX}/leads/{lead_id}",
        json={"status": "accepted"},
        headers=director_headers,
    )
    assert patch_accepted.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert patch_accepted.json()["error"]["code"] == "lead_decision_endpoint_required"

    accept_response = auth_client.post(
        f"{API_V1_PREFIX}/leads/{lead_id}/accept",
        json={"group_id": group["id"]},
        headers=director_headers,
    )
    assert accept_response.status_code == status.HTTP_200_OK, accept_response.text
    accepted: dict[str, Any] = accept_response.json()
    student_id: UUID = UUID(accepted["student_id"])
    invoice_id: str = accepted["invoice_id"]
    assert accepted["lead"]["status"] == "accepted"
    assert accepted["lead"]["student_id"] == str(student_id)
    assert accepted["lead"]["group_id"] == group["id"]
    assert accepted["temporary_password"] is not None
    assert len(accepted["temporary_password"]) >= 15
    assert accepted["lead"]["phone"] == phone
    enrollments = auth_client.get(f"{API_V1_PREFIX}/groups/{group['id']}/students", headers=admin_headers)
    assert enrollments.status_code == status.HTTP_200_OK
    assert any(item["student_id"] == str(student_id) and item["status"] == "active" for item in enrollments.json())
    invoices = auth_client.get(f"{API_V1_PREFIX}/invoices?student_id={student_id}", headers=admin_headers)
    assert invoices.status_code == status.HTTP_200_OK
    assert [item["id"] for item in invoices.json()] == [invoice_id]
    assert invoices.json()[0]["amount_minor"] == 200000
    assert invoices.json()[0]["status"] == "unpaid"
    repeat_accept = auth_client.post(
        f"{API_V1_PREFIX}/leads/{lead_id}/accept",
        json={"group_id": group["id"]},
        headers=director_headers,
    )
    assert repeat_accept.status_code == status.HTTP_409_CONFLICT
    assert repeat_accept.json()["error"]["code"] == "lead_already_accepted"

    accruals_after_accept = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=admin_headers).json()
    fixed = [item for item in accruals_after_accept if item["source_type"] == "accepted_lead"]
    assert len(fixed) == 1
    assert fixed[0]["amount_minor"] == 100000
    assert fixed[0]["recipient_id"] == str(manager_id)
    partial_payment = auth_client.post(
        f"{API_V1_PREFIX}/invoices/{invoice_id}/payments",
        json={"amount_minor": 50000, "method": "card_terminal"},
        headers=director_headers,
    )
    assert partial_payment.status_code == status.HTTP_201_CREATED, partial_payment.text
    accruals_after_partial = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=admin_headers).json()
    first_payment = [item for item in accruals_after_partial if item["source_type"] == "first_payment"]
    assert len(first_payment) == 1
    assert first_payment[0]["amount_minor"] == 2500
    assert first_payment[0]["status"] == "accrued"
    final_payment = auth_client.post(
        f"{API_V1_PREFIX}/invoices/{invoice_id}/payments",
        json={"amount_minor": 150000, "method": "bank_transfer"},
        headers=director_headers,
    )
    assert final_payment.status_code == status.HTTP_201_CREATED, final_payment.text
    accruals_after_second = auth_client.get(f"{API_V1_PREFIX}/payroll/accruals", headers=admin_headers).json()
    assert len([item for item in accruals_after_second if item["source_type"] == "first_payment"]) == 1

    retention_created: int = _run_session_operation(lambda session: process_retention_bonuses(session))
    assert retention_created == 1
    retention_repeat: int = _run_session_operation(lambda session: process_retention_bonuses(session))
    assert retention_repeat == 0
    retention_accruals = auth_client.get(
        f"{API_V1_PREFIX}/payroll/accruals?recipient_id={manager_id}",
        headers=director_headers,
    ).json()
    assert len([item for item in retention_accruals if item["source_type"] == "retention"]) == 1
    retention_item = next(item for item in retention_accruals if item["source_type"] == "retention")
    assert retention_item["amount_minor"] == 50000
    manager_own_accruals = auth_client.get(
        f"{API_V1_PREFIX}/payroll/accruals",
        headers=manager_headers,
    ).json()
    assert len(manager_own_accruals) == 3
    outsider_accruals = auth_client.get(
        f"{API_V1_PREFIX}/payroll/accruals",
        headers=outsider_manager_headers,
    ).json()
    assert outsider_accruals == []

    refund = auth_client.post(
        f"{API_V1_PREFIX}/invoices/{invoice_id}/payments",
        json={"amount_minor": -200000, "method": "bank_transfer"},
        headers=director_headers,
    )
    assert refund.status_code == status.HTTP_201_CREATED, refund.text
    assert refund.json()["invoice_status"] == "refunded"
    reversed_accruals = auth_client.get(
        f"{API_V1_PREFIX}/payroll/accruals?status=reversed",
        headers=admin_headers,
    ).json()
    assert len(reversed_accruals) == 1
    assert reversed_accruals[0]["source_type"] == "first_payment"
    assert reversed_accruals[0]["amount_minor"] == 2500

    periods = auth_client.get(f"{API_V1_PREFIX}/payroll/periods", headers=director_headers)
    assert periods.status_code == status.HTTP_200_OK
    assert len(periods.json()) == 1
    period_id: str = periods.json()[0]["id"]
    export_json = auth_client.get(
        f"{API_V1_PREFIX}/payroll/periods/{period_id}/export?format=json",
        headers=director_headers,
    )
    assert export_json.status_code == status.HTTP_200_OK
    assert len(export_json.json()) == 3
    export_csv = auth_client.get(
        f"{API_V1_PREFIX}/payroll/periods/{period_id}/export?format=csv",
        headers=director_headers,
    )
    assert export_csv.status_code == status.HTTP_200_OK
    assert export_csv.headers["content-type"].startswith("text/csv")
    assert "attachment" in export_csv.headers["content-disposition"]
    csv_lines = export_csv.text.strip().splitlines()
    assert csv_lines[0].startswith("accrual_id,recipient_id,recipient_type")
    assert len(csv_lines) == 4
    bad_export = auth_client.get(
        f"{API_V1_PREFIX}/payroll/periods/{period_id}/export?format=xml",
        headers=director_headers,
    )
    assert bad_export.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert bad_export.json()["error"]["code"] == "invalid_export_format"
    close_response = auth_client.post(
        f"{API_V1_PREFIX}/payroll/periods/{period_id}/close",
        headers=director_headers,
    )
    assert close_response.status_code == status.HTTP_200_OK, close_response.text
    assert close_response.json()["status"] == "closed"
    assert close_response.json()["closed_by"] == str(director_id)
    close_again = auth_client.post(
        f"{API_V1_PREFIX}/payroll/periods/{period_id}/close",
        headers=director_headers,
    )
    assert close_again.status_code == status.HTTP_409_CONFLICT
    assert close_again.json()["error"]["code"] == "payroll_period_not_open"
    approved = auth_client.get(
        f"{API_V1_PREFIX}/payroll/accruals?status=approved",
        headers=admin_headers,
    ).json()
    assert len(approved) == 2
    unauthorized_periods = auth_client.get(f"{API_V1_PREFIX}/payroll/periods", headers=manager_headers)
    assert unauthorized_periods.status_code == status.HTTP_403_FORBIDDEN

    second_lead = auth_client.post(
        f"{API_V1_PREFIX}/leads",
        json={"name": "Пётр Отказ", "email": _unique_email(), "branch_id": branch["id"]},
        headers=director_headers,
    )
    assert second_lead.status_code == status.HTTP_201_CREATED, second_lead.text
    second_lead_id: str = second_lead.json()["id"]
    rejected = auth_client.post(
        f"{API_V1_PREFIX}/leads/{second_lead_id}/reject",
        json={"reason": "Не отвечает"},
        headers=manager_headers,
    )
    assert rejected.status_code == status.HTTP_200_OK, rejected.text
    assert rejected.json()["status"] == "rejected"
    assert rejected.json()["comment"] == "Не отвечает"
    accept_rejected = auth_client.post(
        f"{API_V1_PREFIX}/leads/{second_lead_id}/accept",
        json={"group_id": group["id"]},
        headers=director_headers,
    )
    assert accept_rejected.status_code == status.HTTP_409_CONFLICT
    assert accept_rejected.json()["error"]["code"] == "lead_not_acceptable"
    _db_execute(
        "UPDATE leads SET updated_at = $2 WHERE id = $1",
        UUID(second_lead_id),
        datetime.now(UTC) - timedelta(days=400),
    )
    anonymized: int = _run_session_operation(lambda session: anonymize_expired_leads(session))
    assert anonymized >= 1
    anonymized_row = auth_client.get(f"{API_V1_PREFIX}/leads/{second_lead_id}", headers=director_headers)
    assert anonymized_row.status_code == status.HTTP_200_OK
    assert anonymized_row.json()["name"] == "Анонимный лид"
    assert anonymized_row.json()["email"] is None
    assert anonymized_row.json()["phone"] is None
    assert anonymized_row.json()["anonymized_at"] is not None
    assert outsider_manager_id  # менеджер без доступа участвовал в проверках
