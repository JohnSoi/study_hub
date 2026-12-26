"""
Интеграционные тесты модуля analytics: агрегаты отчётов, граничные периоды и доступ.
"""

import asyncio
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


def _create_branch(
    client: TestClient,
    headers: dict[str, str],
    **overrides: Any,
) -> dict[str, Any]:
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


def _create_course(
    client: TestClient,
    headers: dict[str, str],
    topics: list[str],
) -> dict[str, Any]:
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


def _create_recruiting_group(
    client: TestClient,
    headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    start_date: date,
    academic_head_id: UUID | None = None,
    capacity: int = 10,
) -> dict[str, Any]:
    """Создаёт группу в статусе `recruiting`."""
    body: dict[str, Any] = {
        "course_id": course_id,
        "branch_id": branch_id,
        "title": f"test-group-{uuid4().hex[:8]}",
        "start_date": start_date.isoformat(),
        "capacity": capacity,
    }

    if academic_head_id is not None:
        body["academic_head_id"] = str(academic_head_id)

    response = client.post(f"{API_V1_PREFIX}/groups", json=body, headers=headers)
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


def _activate_group(
    client: TestClient,
    headers: dict[str, str],
    *,
    group_id: str,
    teacher_id: UUID,
    start_date: date,
) -> list[dict[str, Any]]:
    """Назначает преподавателя, задаёт слот и активирует группу с занятиями."""
    assign = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/teachers",
        json={"teacher_id": str(teacher_id), "is_primary": True},
        headers=headers,
    )
    assert assign.status_code == status.HTTP_201_CREATED, assign.text
    slots = client.put(
        f"{API_V1_PREFIX}/groups/{group_id}/schedule-slots",
        json={"slots": [{"weekday": start_date.isoweekday(), "starts_local_time": "18:00", "format": "offline"}]},
        headers=headers,
    )
    assert slots.status_code == status.HTTP_200_OK, slots.text
    active = client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/status",
        json={"status": "active"},
        headers=headers,
    )
    assert active.status_code == status.HTTP_200_OK, active.text
    lessons = client.get(f"{API_V1_PREFIX}/groups/{group_id}/lessons", headers=headers)
    assert lessons.status_code == status.HTTP_200_OK, lessons.text
    payload: list[dict[str, Any]] = lessons.json()
    return payload


def _analytics_url(path: str, from_date: date, to_date: date, tz: str | None = None) -> str:
    """Собирает URL отчёта аналитики с периодом."""
    url: str = f"{API_V1_PREFIX}/analytics/{path}?from={from_date.isoformat()}&to={to_date.isoformat()}"

    if tz is not None:
        url = f"{url}&tz={tz}"

    return url


def test_analytics_reports_periods_and_access(auth_client: TestClient) -> None:
    """Проверяет агрегаты всех отчётов, граничные периоды, роли и изоляцию чужих данных."""
    admin_headers = _admin_headers(auth_client)
    branch_one = _create_branch(auth_client, admin_headers, currency="RUB")
    branch_two = _create_branch(auth_client, admin_headers, currency="USD")
    director_one_id, director_one_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="director",
        branch_id=branch_one["id"],
    )
    director_two_id, director_two_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="director",
        branch_id=branch_two["id"],
    )
    director_one_headers = _headers_for(auth_client, director_one_email)
    director_two_headers = _headers_for(auth_client, director_two_email)
    head_id, head_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch_one["id"],
    )
    head_headers = _headers_for(auth_client, head_email)
    manager_id, manager_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        branch_id=branch_one["id"],
        access_level="view",
    )
    manager_headers = _headers_for(auth_client, manager_email)

    course = _create_course(auth_client, admin_headers, topics=["Topic 1", "Topic 2", "Topic 3"])
    plan = _create_plan(auth_client, admin_headers, course["id"], branch_one["id"])
    teacher_id, teacher_email = _create_teacher_with_access(auth_client, admin_headers, branch_one["id"])
    other_teacher_id, other_teacher_email = _create_teacher_with_access(
        auth_client,
        admin_headers,
        branch_one["id"],
    )
    teacher_headers = _headers_for(auth_client, teacher_email)
    other_teacher_headers = _headers_for(auth_client, other_teacher_email)
    rate = auth_client.post(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rates",
        json={"course_id": course["id"], "amount_minor": 10000, "currency": "RUB"},
        headers=admin_headers,
    )
    assert rate.status_code == status.HTTP_201_CREATED, rate.text
    _db_execute(
        "UPDATE teacher_rates SET valid_from = $2 WHERE id = $1",
        UUID(rate.json()["id"]),
        datetime.now(UTC) - timedelta(days=10),
    )

    start_date: date = date.today() + timedelta(days=30)
    group = _create_recruiting_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_one["id"],
        start_date=start_date,
        academic_head_id=head_id,
    )
    group_id: str = group["id"]
    student_email: str = _unique_email()
    student_id: UUID = _create_user_in_db(student_email, "student")
    other_student_email: str = _unique_email()
    other_student_id: UUID = _create_user_in_db(other_student_email, "student")
    parent_email: str = _unique_email()
    parent_id: UUID = _create_user_in_db(parent_email, "parent")
    _db_execute(
        "INSERT INTO guardian_links (guardian_id, student_id, relation, status, confirmed_at) "
        "VALUES ($1, $2, 'parent', 'active', now())",
        parent_id,
        student_id,
    )
    student_headers = _headers_for(auth_client, student_email)
    other_student_headers = _headers_for(auth_client, other_student_email)
    parent_headers = _headers_for(auth_client, parent_email)
    enroll = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/students",
        json={"student_id": str(student_id)},
        headers=admin_headers,
    )
    assert enroll.status_code == status.HTTP_201_CREATED, enroll.text
    lessons = _activate_group(
        auth_client,
        admin_headers,
        group_id=group_id,
        teacher_id=teacher_id,
        start_date=start_date,
    )
    assert len(lessons) == 3

    today: date = date.today()
    period_from: date = today - timedelta(days=30)
    period_to: date = today
    lesson_starts: list[datetime] = [
        datetime.now(UTC) - timedelta(days=5),
        datetime.now(UTC) - timedelta(days=3),
        datetime.now(UTC) - timedelta(days=1),
    ]

    for lesson, starts_at in zip(lessons, lesson_starts, strict=True):
        _db_execute(
            "UPDATE lessons SET starts_at = $2, ends_at = $3 WHERE id = $1",
            UUID(lesson["id"]),
            starts_at,
            starts_at + timedelta(hours=1),
        )

    held_first = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[0]['id']}/held",
        headers=admin_headers,
    )
    assert held_first.status_code == status.HTTP_200_OK, held_first.text
    held_second = auth_client.post(
        f"{API_V1_PREFIX}/lessons/{lessons[1]['id']}/held",
        headers=admin_headers,
    )
    assert held_second.status_code == status.HTTP_200_OK, held_second.text

    invoice_one = auth_client.post(
        f"{API_V1_PREFIX}/invoices",
        json={
            "student_id": str(student_id),
            "subscription_plan_id": plan["id"],
            "due_at": (datetime.now(UTC) + timedelta(days=7)).isoformat(),
        },
        headers=director_one_headers,
    )
    assert invoice_one.status_code == status.HTTP_201_CREATED, invoice_one.text
    payment = auth_client.post(
        f"{API_V1_PREFIX}/invoices/{invoice_one.json()['id']}/payments",
        json={"amount_minor": 100000, "method": "card_terminal"},
        headers=director_one_headers,
    )
    assert payment.status_code == status.HTTP_201_CREATED, payment.text
    overdue_invoice = auth_client.post(
        f"{API_V1_PREFIX}/invoices",
        json={
            "student_id": str(student_id),
            "subscription_plan_id": plan["id"],
            "due_at": (datetime.now(UTC) - timedelta(days=2)).isoformat(),
        },
        headers=director_one_headers,
    )
    assert overdue_invoice.status_code == status.HTTP_201_CREATED, overdue_invoice.text

    for lesson_id, attendance_status in zip(
        (lessons[0]["id"], lessons[1]["id"]),
        ("present", "absent"),
        strict=True,
    ):
        mark = auth_client.put(
            f"{API_V1_PREFIX}/lessons/{lesson_id}/attendance",
            json={"items": [{"student_id": str(student_id), "status": attendance_status}]},
            headers=teacher_headers,
        )
        assert mark.status_code == status.HTTP_200_OK, mark.text

    assignment = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/assignments",
        json={
            "title": "Эссе",
            "due_at": (datetime.now(UTC) + timedelta(days=5)).isoformat(),
            "max_score": 10,
        },
        headers=teacher_headers,
    )
    assert assignment.status_code == status.HTTP_201_CREATED, assignment.text
    submission = auth_client.post(
        f"{API_V1_PREFIX}/assignments/{assignment.json()['id']}/submission",
        data={"text_answer": "Ответ на задание"},
        headers=student_headers,
    )
    assert submission.status_code == status.HTTP_201_CREATED, submission.text
    graded = auth_client.patch(
        f"{API_V1_PREFIX}/submissions/{submission.json()['id']}/grade",
        json={"score": 8, "feedback": "Хорошо"},
        headers=teacher_headers,
    )
    assert graded.status_code == status.HTTP_200_OK, graded.text

    quiz = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group_id}/quizzes",
        json={"title": "Тест", "max_attempts": 1, "passing_score": 60},
        headers=teacher_headers,
    )
    assert quiz.status_code == status.HTTP_201_CREATED, quiz.text
    quiz_id: str = quiz.json()["id"]
    question = auth_client.post(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}/questions",
        json={
            "type": "single_choice",
            "text": "Столица Франции?",
            "options": ["Париж", "Лондон"],
            "correct_answer": "Париж",
            "points": 1,
        },
        headers=teacher_headers,
    )
    assert question.status_code == status.HTTP_201_CREATED, question.text
    published = auth_client.patch(
        f"{API_V1_PREFIX}/quizzes/{quiz_id}",
        json={"status": "published"},
        headers=teacher_headers,
    )
    assert published.status_code == status.HTTP_200_OK, published.text
    attempt = auth_client.post(f"{API_V1_PREFIX}/quizzes/{quiz_id}/attempts", headers=student_headers)
    assert attempt.status_code == status.HTTP_201_CREATED, attempt.text
    submitted_attempt = auth_client.post(
        f"{API_V1_PREFIX}/quiz-attempts/{attempt.json()['id']}/submit",
        json={"answers": {question.json()["id"]: "Париж"}},
        headers=student_headers,
    )
    assert submitted_attempt.status_code == status.HTTP_200_OK, submitted_attempt.text
    assert submitted_attempt.json()["score_percent"] == 100

    rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5},
        headers=student_headers,
    )
    assert rating.status_code == status.HTTP_200_OK, rating.text

    lead_ids: list[str] = []

    for index in range(2):
        lead = auth_client.post(
            f"{API_V1_PREFIX}/leads",
            json={
                "name": f"Лид {index}",
                "phone": f"+7900000000{index}",
                "email": _unique_email(),
                "branch_id": branch_one["id"],
                "course_id": course["id"],
                "source": "manager",
            },
            headers=director_one_headers,
        )
        assert lead.status_code == status.HTTP_201_CREATED, lead.text
        lead_ids.append(lead.json()["id"])

    _db_execute("UPDATE leads SET status = 'accepted' WHERE id = $1", UUID(lead_ids[0]))
    branch_two_group = _create_recruiting_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_two["id"],
        start_date=start_date,
        capacity=5,
    )

    branch_report_response = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", period_from, period_to),
        headers=director_one_headers,
    )
    assert branch_report_response.status_code == status.HTTP_200_OK, branch_report_response.text
    branch_report: dict[str, Any] = branch_report_response.json()
    assert branch_report["branch_id"] == branch_one["id"]
    assert branch_report["currency"] == "RUB"
    assert branch_report["period"] == {
        "from_date": period_from.isoformat(),
        "to_date": period_to.isoformat(),
        "timezone": "UTC",
    }
    assert branch_report["groups_total"] == 1
    assert branch_report["active_groups_total"] == 1
    assert branch_report["capacity_total"] == 10
    assert branch_report["active_students_total"] == 1
    assert branch_report["occupancy_percent"] == 10.0
    assert branch_report["attendance"] == {
        "total_marks": 2,
        "present": 1,
        "late": 0,
        "absent": 1,
        "excused": 0,
        "makeup_attended": 0,
        "attended": 1,
        "attendance_rate_percent": 50.0,
    }
    assert branch_report["revenue"] == {
        "currency": "RUB",
        "invoiced_minor": 200000,
        "invoices_count": 2,
        "payments_minor": 100000,
        "payments_count": 1,
        "refunds_minor": 0,
        "net_payments_minor": 100000,
    }
    assert branch_report["debts"] == {
        "currency": "RUB",
        "overdue_invoices_count": 1,
        "overdue_amount_minor": 100000,
        "uncharged_attendances_count": 0,
        "debt_on_uncharged_attendance_enabled": False,
    }
    assert branch_report["leads"] == {
        "leads_total": 2,
        "leads_accepted": 1,
        "conversion_percent": 50.0,
    }
    assert branch_report["teacher_rating_average"] == 5.0
    assert branch_report["teacher_ratings_count"] == 1

    group_report_response = auth_client.get(
        _analytics_url(f"groups/{group_id}", period_from, period_to),
        headers=teacher_headers,
    )
    assert group_report_response.status_code == status.HTTP_200_OK, group_report_response.text
    group_report: dict[str, Any] = group_report_response.json()
    assert group_report["group_id"] == group_id
    assert group_report["course_id"] == course["id"]
    assert group_report["branch_id"] == branch_one["id"]
    assert group_report["status"] == "active"
    assert group_report["plan_progress"] == {
        "plan_items_total": 3,
        "topics_completed": 2,
        "completion_percent": 66.67,
    }
    assert group_report["attendance"]["present"] == 1
    assert group_report["attendance"]["absent"] == 1
    assert group_report["attendance"]["attendance_rate_percent"] == 50.0
    assert group_report["assignments"] == {
        "assignments_total": 1,
        "submissions_total": 1,
        "graded_total": 1,
        "late_total": 0,
        "average_score_percent": 80.0,
    }
    assert group_report["quizzes"] == {
        "attempts_total": 1,
        "completed_total": 1,
        "passed_total": 1,
        "average_score_percent": 100.0,
    }
    assert group_report["makeups"] == {
        "total": 0,
        "booked": 0,
        "attended": 0,
        "missed": 0,
        "cancelled": 0,
    }
    assert group_report["lessons_total"] == 3
    assert group_report["lessons_held"] == 2

    student_report_response = auth_client.get(
        _analytics_url(f"students/{student_id}", period_from, period_to),
        headers=student_headers,
    )
    assert student_report_response.status_code == status.HTTP_200_OK, student_report_response.text
    student_report: dict[str, Any] = student_report_response.json()
    assert student_report["student_id"] == str(student_id)
    assert student_report["attendance"]["total_marks"] == 2
    assert student_report["submissions"] == {
        "submissions_total": 1,
        "graded_total": 1,
        "late_total": 0,
        "average_score_percent": 80.0,
    }
    assert student_report["quizzes"] == {
        "attempts_total": 1,
        "completed_total": 1,
        "passed_total": 1,
        "average_score_percent": 100.0,
    }
    assert student_report["ratings"] == {
        "ratings_given_count": 1,
        "average_rating_given": 5.0,
    }
    assert student_report["active_subscriptions_count"] == 1
    assert student_report["lessons_remaining_total"] == 2
    assert len(student_report["subscriptions"]) == 1
    assert student_report["subscriptions"][0]["status"] == "active"
    assert student_report["subscriptions"][0]["lessons_used"] == 2
    assert len(student_report["group_history"]) == 1
    assert student_report["group_history"][0]["group_id"] == group_id
    assert student_report["group_history"][0]["status"] == "active"
    assert student_report["transfers_count"] == 0

    teacher_report_response = auth_client.get(
        _analytics_url(f"teachers/{teacher_id}", period_from, period_to),
        headers=teacher_headers,
    )
    assert teacher_report_response.status_code == status.HTTP_200_OK, teacher_report_response.text
    teacher_report: dict[str, Any] = teacher_report_response.json()
    assert teacher_report["teacher_id"] == str(teacher_id)
    assert teacher_report["lessons_total"] == 3
    assert teacher_report["lessons_held"] == 2
    assert teacher_report["teaching_hours"] == 2.0
    assert teacher_report["active_groups_total"] == 1
    assert teacher_report["attendance"]["total_marks"] == 2
    assert teacher_report["accruals_count"] == 2
    assert teacher_report["accruals_total_minor"] == 20000
    assert teacher_report["accruals_by_currency"] == [{"currency": "RUB", "amount_minor": 20000, "count": 2}]
    assert teacher_report["rating_average"] == 5.0
    assert teacher_report["ratings_count"] == 1

    overview_response = auth_client.get(
        _analytics_url("overview", period_from, period_to),
        headers=admin_headers,
    )
    assert overview_response.status_code == status.HTTP_200_OK, overview_response.text
    overview: dict[str, Any] = overview_response.json()
    assert overview["branches_total"] == 2
    assert overview["groups_total"] == 2
    assert overview["active_groups_total"] == 2
    assert overview["capacity_total"] == 15
    assert overview["active_students_total"] == 1
    assert overview["occupancy_percent"] == 6.67
    assert overview["attendance"]["total_marks"] == 2
    revenue_by_currency: dict[str, dict[str, Any]] = {
        item["currency"]: item for item in overview["revenue_by_currency"]
    }
    assert revenue_by_currency["RUB"]["invoiced_minor"] == 200000
    assert revenue_by_currency["RUB"]["payments_minor"] == 100000
    assert revenue_by_currency["USD"]["invoiced_minor"] == 0
    debts_by_currency: dict[str, dict[str, Any]] = {item["currency"]: item for item in overview["debts_by_currency"]}
    assert debts_by_currency["RUB"]["overdue_invoices_count"] == 1
    assert debts_by_currency["RUB"]["overdue_amount_minor"] == 100000
    assert debts_by_currency["USD"]["overdue_invoices_count"] == 0
    assert overview["leads"] == {
        "leads_total": 2,
        "leads_accepted": 1,
        "conversion_percent": 50.0,
    }
    assert overview["teacher_rating_average"] == 5.0
    assert overview["teacher_ratings_count"] == 1

    director_overview = auth_client.get(
        _analytics_url("overview", period_from, period_to),
        headers=director_one_headers,
    )
    assert director_overview.status_code == status.HTTP_200_OK, director_overview.text
    assert director_overview.json()["branches_total"] == 1
    assert director_overview.json()["groups_total"] == 1
    assert director_overview.json()["capacity_total"] == 10
    director_own_branch = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", period_from, period_to),
        headers=director_one_headers,
    )
    assert director_own_branch.status_code == status.HTTP_200_OK
    director_foreign_branch = auth_client.get(
        _analytics_url(f"branches/{branch_two['id']}", period_from, period_to),
        headers=director_one_headers,
    )
    assert director_foreign_branch.status_code == status.HTTP_404_NOT_FOUND
    director_two_branch = auth_client.get(
        _analytics_url(f"branches/{branch_two['id']}", period_from, period_to),
        headers=director_two_headers,
    )
    assert director_two_branch.status_code == status.HTTP_200_OK
    assert director_two_branch.json()["currency"] == "USD"
    assert director_two_branch.json()["revenue"]["invoiced_minor"] == 0
    assert director_two_branch.json()["debts"]["overdue_invoices_count"] == 0
    director_foreign_group = auth_client.get(
        _analytics_url(f"groups/{branch_two_group['id']}", period_from, period_to),
        headers=director_one_headers,
    )
    assert director_foreign_group.status_code == status.HTTP_404_NOT_FOUND

    head_group = auth_client.get(
        _analytics_url(f"groups/{group_id}", period_from, period_to),
        headers=head_headers,
    )
    assert head_group.status_code == status.HTTP_200_OK
    head_teacher = auth_client.get(
        _analytics_url(f"teachers/{teacher_id}", period_from, period_to),
        headers=head_headers,
    )
    assert head_teacher.status_code == status.HTTP_200_OK
    head_foreign_group = auth_client.get(
        _analytics_url(f"groups/{branch_two_group['id']}", period_from, period_to),
        headers=head_headers,
    )
    assert head_foreign_group.status_code == status.HTTP_404_NOT_FOUND
    head_foreign_teacher = auth_client.get(
        _analytics_url(f"teachers/{other_teacher_id}", period_from, period_to),
        headers=head_headers,
    )
    assert head_foreign_teacher.status_code == status.HTTP_404_NOT_FOUND

    parent_report = auth_client.get(
        _analytics_url(f"students/{student_id}", period_from, period_to),
        headers=parent_headers,
    )
    assert parent_report.status_code == status.HTTP_200_OK, parent_report.text
    assert parent_report.json()["student_id"] == str(student_id)
    parent_other_student = auth_client.get(
        _analytics_url(f"students/{other_student_id}", period_from, period_to),
        headers=parent_headers,
    )
    assert parent_other_student.status_code == status.HTTP_404_NOT_FOUND
    director_student = auth_client.get(
        _analytics_url(f"students/{student_id}", period_from, period_to),
        headers=director_one_headers,
    )
    assert director_student.status_code == status.HTTP_200_OK
    other_student_self = auth_client.get(
        _analytics_url(f"students/{other_student_id}", period_from, period_to),
        headers=other_student_headers,
    )
    assert other_student_self.status_code == status.HTTP_200_OK
    assert other_student_self.json()["group_history"] == []
    student_other = auth_client.get(
        _analytics_url(f"students/{other_student_id}", period_from, period_to),
        headers=student_headers,
    )
    assert student_other.status_code == status.HTTP_404_NOT_FOUND

    forbidden_group = auth_client.get(
        _analytics_url(f"groups/{group_id}", period_from, period_to),
        headers=student_headers,
    )
    assert forbidden_group.status_code == status.HTTP_403_FORBIDDEN
    forbidden_branch = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", period_from, period_to),
        headers=teacher_headers,
    )
    assert forbidden_branch.status_code == status.HTTP_403_FORBIDDEN
    forbidden_overview = auth_client.get(
        _analytics_url("overview", period_from, period_to),
        headers=teacher_headers,
    )
    assert forbidden_overview.status_code == status.HTTP_403_FORBIDDEN
    forbidden_student_for_teacher = auth_client.get(
        _analytics_url(f"students/{student_id}", period_from, period_to),
        headers=teacher_headers,
    )
    assert forbidden_student_for_teacher.status_code == status.HTTP_403_FORBIDDEN
    forbidden_manager = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", period_from, period_to),
        headers=manager_headers,
    )
    assert forbidden_manager.status_code == status.HTTP_403_FORBIDDEN
    forbidden_head_student = auth_client.get(
        _analytics_url(f"students/{student_id}", period_from, period_to),
        headers=head_headers,
    )
    assert forbidden_head_student.status_code == status.HTTP_403_FORBIDDEN
    unauthorized = auth_client.get(_analytics_url("overview", period_from, period_to))
    assert unauthorized.status_code == status.HTTP_401_UNAUTHORIZED

    teacher_group_other_branch = auth_client.get(
        _analytics_url(f"groups/{branch_two_group['id']}", period_from, period_to),
        headers=teacher_headers,
    )
    assert teacher_group_other_branch.status_code == status.HTTP_404_NOT_FOUND
    teacher_other_teacher = auth_client.get(
        _analytics_url(f"teachers/{other_teacher_id}", period_from, period_to),
        headers=teacher_headers,
    )
    assert teacher_other_teacher.status_code == status.HTTP_404_NOT_FOUND
    other_teacher_own_report = auth_client.get(
        _analytics_url(f"teachers/{other_teacher_id}", period_from, period_to),
        headers=other_teacher_headers,
    )
    assert other_teacher_own_report.status_code == status.HTTP_200_OK
    assert other_teacher_own_report.json()["lessons_total"] == 0
    assert other_teacher_own_report.json()["accruals_count"] == 0

    unknown_branch = auth_client.get(
        _analytics_url(f"branches/{uuid4()}", period_from, period_to),
        headers=admin_headers,
    )
    assert unknown_branch.status_code == status.HTTP_404_NOT_FOUND
    unknown_group = auth_client.get(
        _analytics_url(f"groups/{uuid4()}", period_from, period_to),
        headers=admin_headers,
    )
    assert unknown_group.status_code == status.HTTP_404_NOT_FOUND
    unknown_student = auth_client.get(
        _analytics_url(f"students/{uuid4()}", period_from, period_to),
        headers=admin_headers,
    )
    assert unknown_student.status_code == status.HTTP_404_NOT_FOUND
    unknown_teacher = auth_client.get(
        _analytics_url(f"teachers/{uuid4()}", period_from, period_to),
        headers=admin_headers,
    )
    assert unknown_teacher.status_code == status.HTTP_404_NOT_FOUND
    teacher_as_student = auth_client.get(
        _analytics_url(f"students/{teacher_id}", period_from, period_to),
        headers=admin_headers,
    )
    assert teacher_as_student.status_code == status.HTTP_404_NOT_FOUND
    student_as_teacher = auth_client.get(
        _analytics_url(f"teachers/{student_id}", period_from, period_to),
        headers=admin_headers,
    )
    assert student_as_teacher.status_code == status.HTTP_404_NOT_FOUND

    empty_from: date = date(2020, 1, 1)
    empty_to: date = date(2020, 1, 31)
    empty_branch = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", empty_from, empty_to),
        headers=admin_headers,
    )
    assert empty_branch.status_code == status.HTTP_200_OK, empty_branch.text
    assert empty_branch.json()["attendance"] == {
        "total_marks": 0,
        "present": 0,
        "late": 0,
        "absent": 0,
        "excused": 0,
        "makeup_attended": 0,
        "attended": 0,
        "attendance_rate_percent": None,
    }
    assert empty_branch.json()["revenue"]["invoiced_minor"] == 0
    assert empty_branch.json()["revenue"]["invoices_count"] == 0
    assert empty_branch.json()["revenue"]["payments_minor"] == 0
    assert empty_branch.json()["leads"] == {
        "leads_total": 0,
        "leads_accepted": 0,
        "conversion_percent": None,
    }
    assert empty_branch.json()["teacher_rating_average"] is None
    assert empty_branch.json()["teacher_ratings_count"] == 0
    assert empty_branch.json()["groups_total"] == 1
    assert empty_branch.json()["debts"]["overdue_invoices_count"] == 1
    empty_group = auth_client.get(
        _analytics_url(f"groups/{group_id}", empty_from, empty_to),
        headers=admin_headers,
    )
    assert empty_group.status_code == status.HTTP_200_OK
    assert empty_group.json()["attendance"]["total_marks"] == 0
    assert empty_group.json()["assignments"]["submissions_total"] == 0
    assert empty_group.json()["assignments"]["average_score_percent"] is None
    assert empty_group.json()["quizzes"]["attempts_total"] == 0
    assert empty_group.json()["makeups"]["total"] == 0
    assert empty_group.json()["lessons_total"] == 0
    assert empty_group.json()["lessons_held"] == 0
    empty_student = auth_client.get(
        _analytics_url(f"students/{student_id}", empty_from, empty_to),
        headers=admin_headers,
    )
    assert empty_student.status_code == status.HTTP_200_OK
    assert empty_student.json()["attendance"]["total_marks"] == 0
    assert empty_student.json()["submissions"]["submissions_total"] == 0
    assert empty_student.json()["quizzes"]["attempts_total"] == 0
    assert empty_student.json()["ratings"]["ratings_given_count"] == 0
    assert empty_student.json()["ratings"]["average_rating_given"] is None
    assert empty_student.json()["active_subscriptions_count"] == 1
    assert empty_student.json()["lessons_remaining_total"] == 2
    empty_teacher = auth_client.get(
        _analytics_url(f"teachers/{teacher_id}", empty_from, empty_to),
        headers=admin_headers,
    )
    assert empty_teacher.status_code == status.HTTP_200_OK
    assert empty_teacher.json()["lessons_total"] == 0
    assert empty_teacher.json()["lessons_held"] == 0
    assert empty_teacher.json()["teaching_hours"] == 0.0
    assert empty_teacher.json()["attendance"]["total_marks"] == 0
    assert empty_teacher.json()["accruals_count"] == 0
    assert empty_teacher.json()["accruals_total_minor"] == 0
    assert empty_teacher.json()["accruals_by_currency"] == []
    assert empty_teacher.json()["rating_average"] == 5.0
    assert empty_teacher.json()["ratings_count"] == 1

    max_span_from: date = today - timedelta(days=366)
    max_span = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", max_span_from, today),
        headers=admin_headers,
    )
    assert max_span.status_code == status.HTTP_200_OK, max_span.text
    moscow_report = auth_client.get(
        _analytics_url(f"branches/{branch_one['id']}", period_from, period_to, tz="Europe/Moscow"),
        headers=admin_headers,
    )
    assert moscow_report.status_code == status.HTTP_200_OK
    assert moscow_report.json()["period"]["timezone"] == "Europe/Moscow"

    bad_periods: list[tuple[date, date, str | None]] = [
        (today, period_from, None),
        (today - timedelta(days=367), today, None),
        (today + timedelta(days=1), today + timedelta(days=2), None),
        (date(1969, 12, 31), date(1970, 1, 2), None),
        (period_from, period_to, "Invalid/Timezone"),
    ]

    for bad_from, bad_to, bad_tz in bad_periods:
        invalid = auth_client.get(
            _analytics_url(f"branches/{branch_one['id']}", bad_from, bad_to, tz=bad_tz),
            headers=admin_headers,
        )
        assert invalid.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT, invalid.text
        assert invalid.json()["error"]["code"] == "invalid_query"
        assert invalid.json()["error"]["message"]

    assert director_one_id and director_two_id and manager_id and other_teacher_id
