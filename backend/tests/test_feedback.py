"""
Интеграционные тесты модуля feedback: отзывы, оценки преподавателей и модерация.
"""

import asyncio
import json
from datetime import date, timedelta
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


def _create_course(client: TestClient, headers: dict[str, str]) -> dict[str, Any]:
    """Создаёт тестовый курс."""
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
    return course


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


def _create_student(
    client: TestClient,
    admin_headers: dict[str, str],
    group_id: str,
    *,
    enroll: bool = True,
) -> tuple[UUID, str, dict[str, str]]:
    """Создаёт студента и при необходимости зачисляет в группу."""
    email: str = _unique_email()
    student_id: UUID = _create_user_in_db(email, "student")

    if enroll:
        enroll_response = client.post(
            f"{API_V1_PREFIX}/groups/{group_id}/students",
            json={"student_id": str(student_id)},
            headers=admin_headers,
        )
        assert enroll_response.status_code == status.HTTP_201_CREATED, enroll_response.text

    return student_id, email, _headers_for(client, email)


def _create_recruiting_group(
    client: TestClient,
    admin_headers: dict[str, str],
    course_id: str,
    branch_id: str,
    *,
    teacher_id: UUID | None = None,
    academic_head_id: UUID | None = None,
) -> dict[str, Any]:
    """Создаёт группу в статусе `recruiting`, назначает преподавателя и завуча."""
    body: dict[str, Any] = {
        "course_id": course_id,
        "branch_id": branch_id,
        "title": f"test-group-{uuid4().hex[:8]}",
        "start_date": (date.today() + timedelta(days=30)).isoformat(),
        "capacity": 20,
    }

    if academic_head_id is not None:
        body["academic_head_id"] = str(academic_head_id)

    response = client.post(f"{API_V1_PREFIX}/groups", json=body, headers=admin_headers)
    assert response.status_code == status.HTTP_201_CREATED, response.text
    group: dict[str, Any] = response.json()
    recruiting = client.post(
        f"{API_V1_PREFIX}/groups/{group['id']}/status",
        json={"status": "recruiting"},
        headers=admin_headers,
    )
    assert recruiting.status_code == status.HTTP_200_OK, recruiting.text

    if teacher_id is not None:
        assign = client.post(
            f"{API_V1_PREFIX}/groups/{group['id']}/teachers",
            json={"teacher_id": str(teacher_id), "is_primary": True},
            headers=admin_headers,
        )
        assert assign.status_code == status.HTTP_201_CREATED, assign.text

    return group


def _fetch_outbox_events(event_type: str) -> list[dict[str, Any]]:
    """Читает outbox-события указанного типа."""
    rows = _db_fetch("SELECT payload FROM outbox_events WHERE event_type = $1", event_type)
    events: list[dict[str, Any]] = []

    for row in rows:
        raw_payload: Any = row["payload"]
        parsed: dict[str, Any] = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
        events.append(parsed)

    return events


def test_course_reviews_moderation_public_feed_and_scoping(auth_client: TestClient) -> None:
    """Проверяет отзывы о курсах, модерацию, публичную ленту и ограничение области видимости."""
    admin_headers = _admin_headers(auth_client)
    branch_one = _create_branch(auth_client, admin_headers)
    branch_two = _create_branch(auth_client, admin_headers)
    manager_one_id, manager_one_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        branch_id=branch_one["id"],
        access_level="view",
    )
    manager_two_id, manager_two_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        branch_id=branch_two["id"],
        access_level="view",
    )
    manager_one_headers = _headers_for(auth_client, manager_one_email)
    manager_two_headers = _headers_for(auth_client, manager_two_email)
    teacher_id, teacher_email = _create_teacher_with_access(auth_client, admin_headers, branch_one["id"])
    teacher_headers = _headers_for(auth_client, teacher_email)
    course = _create_course(auth_client, admin_headers)
    group = _create_recruiting_group(
        auth_client,
        admin_headers,
        course["id"],
        branch_one["id"],
        teacher_id=teacher_id,
    )
    student_id, _student_email, student_headers = _create_student(
        auth_client,
        admin_headers,
        group["id"],
    )
    _outsider_id, _outsider_email, outsider_headers = _create_student(
        auth_client,
        admin_headers,
        group["id"],
        enroll=False,
    )

    review_create = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        json={"rating": 5, "text": "Отличный курс"},
        headers=student_headers,
    )
    assert review_create.status_code == status.HTTP_201_CREATED, review_create.text
    review: dict[str, Any] = review_create.json()
    review_id: str = review["id"]
    assert review["status"] == "pending"
    assert review["is_public"] is False
    assert review["author_user_id"] == str(student_id)
    assert review["moderated_by"] is None
    outsider_create = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        json={"rating": 5, "text": "Чужой отзыв"},
        headers=outsider_headers,
    )
    assert outsider_create.status_code == status.HTTP_403_FORBIDDEN
    assert outsider_create.json()["error"]["code"] == "course_record_required"
    teacher_create = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        json={"rating": 5, "text": "Отзыв преподавателя"},
        headers=teacher_headers,
    )
    assert teacher_create.status_code == status.HTTP_403_FORBIDDEN
    student_list = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        headers=student_headers,
    )
    assert student_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in student_list.json()] == [review_id]
    outsider_list = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        headers=outsider_headers,
    )
    assert outsider_list.status_code == status.HTTP_200_OK
    assert outsider_list.json() == []
    manager_list = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        headers=manager_one_headers,
    )
    assert manager_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in manager_list.json()] == [review_id]
    foreign_manager_list = auth_client.get(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        headers=manager_two_headers,
    )
    assert foreign_manager_list.status_code == status.HTTP_404_NOT_FOUND
    public_before = auth_client.get(f"{API_V1_PREFIX}/public/reviews")
    assert public_before.status_code == status.HTTP_200_OK
    assert all(item["id"] != review_id for item in public_before.json())

    queue_one = auth_client.get(f"{API_V1_PREFIX}/moderation/queue", headers=manager_one_headers)
    assert queue_one.status_code == status.HTTP_200_OK
    assert [item["id"] for item in queue_one.json()["reviews"]] == [review_id]
    queue_two = auth_client.get(f"{API_V1_PREFIX}/moderation/queue", headers=manager_two_headers)
    assert queue_two.status_code == status.HTTP_200_OK
    assert queue_two.json()["reviews"] == []
    teacher_queue = auth_client.get(f"{API_V1_PREFIX}/moderation/queue", headers=teacher_headers)
    assert teacher_queue.status_code == status.HTTP_403_FORBIDDEN
    foreign_moderate = auth_client.post(
        f"{API_V1_PREFIX}/reviews/{review_id}/moderate",
        json={"decision": "approve"},
        headers=manager_two_headers,
    )
    assert foreign_moderate.status_code == status.HTTP_404_NOT_FOUND
    approved = auth_client.post(
        f"{API_V1_PREFIX}/reviews/{review_id}/moderate",
        json={"decision": "approve"},
        headers=manager_one_headers,
    )
    assert approved.status_code == status.HTTP_200_OK, approved.text
    assert approved.json()["status"] == "approved"
    assert approved.json()["is_public"] is True
    assert approved.json()["moderated_by"] == str(manager_one_id)
    assert approved.json()["moderated_at"] is not None
    public_after = auth_client.get(f"{API_V1_PREFIX}/public/reviews")
    assert public_after.status_code == status.HTTP_200_OK
    public_item = next(item for item in public_after.json() if item["id"] == review_id)
    assert public_item["course_id"] == course["id"]
    assert public_item["course_title"] == course["title"]
    assert public_item["author_name"] == "Тестовый Пользователь"
    assert public_item["rating"] == 5
    assert public_item["text"] == "Отличный курс"
    filtered_public = auth_client.get(f"{API_V1_PREFIX}/public/reviews?course_id={course['id']}")
    assert filtered_public.status_code == status.HTTP_200_OK
    assert [item["id"] for item in filtered_public.json()] == [review_id]
    events = _fetch_outbox_events("review.moderated")
    matching = [event for event in events if event.get("review_id") == review_id]
    assert len(matching) == 1
    assert matching[0]["decision"] == "approve"
    assert "text" not in matching[0]
    assert "author_name" not in matching[0]
    assert "author_user_id" not in matching[0]

    second_review = auth_client.post(
        f"{API_V1_PREFIX}/courses/{course['id']}/reviews",
        json={"rating": 1, "text": "Не понравилось"},
        headers=student_headers,
    )
    assert second_review.status_code == status.HTTP_201_CREATED
    second_id: str = second_review.json()["id"]
    reject_without_reason = auth_client.post(
        f"{API_V1_PREFIX}/reviews/{second_id}/moderate",
        json={"decision": "reject"},
        headers=manager_one_headers,
    )
    assert reject_without_reason.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert reject_without_reason.json()["error"]["code"] == "moderation_reason_required"
    rejected = auth_client.post(
        f"{API_V1_PREFIX}/reviews/{second_id}/moderate",
        json={"decision": "reject", "reason": "Некорректный текст"},
        headers=manager_one_headers,
    )
    assert rejected.status_code == status.HTTP_200_OK, rejected.text
    assert rejected.json()["status"] == "rejected"
    assert rejected.json()["is_public"] is False
    assert rejected.json()["moderation_reason"] == "Некорректный текст"
    public_after_reject = auth_client.get(f"{API_V1_PREFIX}/public/reviews")
    assert [item["id"] for item in public_after_reject.json()] == [review_id]

    public_create = auth_client.post(
        f"{API_V1_PREFIX}/public/reviews",
        json={"course_id": course["id"], "rating": 4, "text": "Публичная форма"},
        headers=student_headers,
    )
    assert public_create.status_code == status.HTTP_201_CREATED, public_create.text
    assert public_create.json()["status"] == "pending"
    anonymous_public_create = auth_client.post(
        f"{API_V1_PREFIX}/public/reviews",
        json={"course_id": course["id"], "rating": 4, "text": "Без токена"},
    )
    assert anonymous_public_create.status_code == status.HTTP_401_UNAUTHORIZED
    outsider_public_create = auth_client.post(
        f"{API_V1_PREFIX}/public/reviews",
        json={"course_id": course["id"], "rating": 4, "text": "Чужой"},
        headers=outsider_headers,
    )
    assert outsider_public_create.status_code == status.HTTP_403_FORBIDDEN
    assert manager_two_id  # менеджер второго филиала участвовал в проверках


def test_teacher_ratings_aggregates_visibility_moderation_and_exclusion(
    auth_client: TestClient,
) -> None:
    """Проверяет оценки преподавателя, сводку, порог публичной средней, модерацию и исключение."""
    admin_headers = _admin_headers(auth_client)
    branch = _create_branch(auth_client, admin_headers)
    director_id, director_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="director",
        branch_id=branch["id"],
    )
    director_headers = _headers_for(auth_client, director_email)
    head_id, head_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch["id"],
    )
    head_headers = _headers_for(auth_client, head_email)
    _other_head_id, other_head_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="academic_head",
        branch_id=branch["id"],
    )
    other_head_headers = _headers_for(auth_client, other_head_email)
    manager_id, manager_email = _create_staff_via_api(
        auth_client,
        admin_headers,
        role="manager",
        branch_id=branch["id"],
        access_level="view",
    )
    manager_headers = _headers_for(auth_client, manager_email)
    teacher_id, teacher_email = _create_teacher_with_access(auth_client, admin_headers, branch["id"])
    teacher_headers = _headers_for(auth_client, teacher_email)
    course = _create_course(auth_client, admin_headers)
    group = _create_recruiting_group(
        auth_client,
        admin_headers,
        course["id"],
        branch["id"],
        teacher_id=teacher_id,
        academic_head_id=head_id,
    )
    students: list[tuple[UUID, str, dict[str, str]]] = [
        _create_student(auth_client, admin_headers, group["id"]) for _ in range(5)
    ]
    _outsider_id, _outsider_email, outsider_headers = _create_student(
        auth_client,
        admin_headers,
        group["id"],
        enroll=False,
    )
    parent_email: str = _unique_email()
    _create_user_in_db(parent_email, "parent")
    parent_headers = _headers_for(auth_client, parent_email)
    student_one_id, _email_one, student_one_headers = students[0]
    student_two_headers = students[1][2]
    student_three_headers = students[2][2]
    student_four_headers = students[3][2]
    student_five_headers = students[4][2]

    self_rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{student_one_id}/rating",
        json={"rating": 5},
        headers=student_one_headers,
    )
    assert self_rating.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert self_rating.json()["error"]["code"] == "self_rating_forbidden"
    outsider_rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5},
        headers=outsider_headers,
    )
    assert outsider_rating.status_code == status.HTTP_403_FORBIDDEN
    assert outsider_rating.json()["error"]["code"] == "rating_not_allowed"
    parent_rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5},
        headers=parent_headers,
    )
    assert parent_rating.status_code == status.HTTP_403_FORBIDDEN
    admin_rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5},
        headers=admin_headers,
    )
    assert admin_rating.status_code == status.HTTP_403_FORBIDDEN

    first = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5, "comment": "Отличный преподаватель"},
        headers=student_one_headers,
    )
    assert first.status_code == status.HTTP_200_OK, first.text
    assert first.json()["comment_status"] == "pending"
    assert first.json()["comment_is_public"] is False
    own_rating = auth_client.get(f"{API_V1_PREFIX}/teachers/{teacher_id}/rating", headers=student_one_headers)
    assert own_rating.status_code == status.HTTP_200_OK
    assert own_rating.json()["rating"] == 5
    missing_own = auth_client.get(f"{API_V1_PREFIX}/teachers/{teacher_id}/rating", headers=student_two_headers)
    assert missing_own.status_code == status.HTTP_404_NOT_FOUND
    teacher_own_get = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        headers=teacher_headers,
    )
    assert teacher_own_get.status_code == status.HTTP_403_FORBIDDEN

    for headers, rating_value, comment in (
        (student_two_headers, 4, "Хороший"),
        (student_three_headers, 3, None),
        (student_four_headers, 2, "Спорный"),
    ):
        payload: dict[str, Any] = {"rating": rating_value}

        if comment is not None:
            payload["comment"] = comment

        response = auth_client.put(
            f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
            json=payload,
            headers=headers,
        )
        assert response.status_code == status.HTTP_200_OK, response.text

    summary_four = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=teacher_headers,
    )
    assert summary_four.status_code == status.HTTP_200_OK, summary_four.text
    four_payload: dict[str, Any] = summary_four.json()
    assert four_payload["ratings_count"] == 4
    assert four_payload["average_rating"] == 3.5
    assert four_payload["public_average_rating"] is None
    assert four_payload["enough_ratings"] is False
    assert four_payload["min_ratings_count"] == 5
    assert four_payload["approved_comments"] == []
    assert four_payload["ratings"] == []

    approved_comment = auth_client.post(
        f"{API_V1_PREFIX}/teacher-ratings/{first.json()['id']}/moderate",
        json={"decision": "approve"},
        headers=manager_headers,
    )
    assert approved_comment.status_code == status.HTTP_200_OK, approved_comment.text
    assert approved_comment.json()["comment_status"] == "approved"
    assert approved_comment.json()["comment_is_public"] is True

    fifth = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 5, "comment": "Лучший"},
        headers=student_five_headers,
    )
    assert fifth.status_code == status.HTTP_200_OK, fifth.text
    summary_five = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=teacher_headers,
    )
    assert summary_five.status_code == status.HTTP_200_OK
    five_payload: dict[str, Any] = summary_five.json()
    assert five_payload["ratings_count"] == 5
    assert five_payload["average_rating"] == 3.8
    assert five_payload["public_average_rating"] == 3.8
    assert five_payload["enough_ratings"] is True
    assert five_payload["approved_comments"] == ["Отличный преподаватель"]
    assert five_payload["ratings"] == []

    student_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=student_one_headers,
    )
    assert student_summary.status_code == status.HTTP_200_OK
    assert student_summary.json()["ratings"] == []
    assert student_summary.json()["public_average_rating"] == 3.8
    outsider_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=outsider_headers,
    )
    assert outsider_summary.status_code == status.HTTP_200_OK

    admin_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=admin_headers,
    )
    assert admin_summary.status_code == status.HTTP_200_OK
    assert len(admin_summary.json()["ratings"]) == 5
    assert {item["student_id"] for item in admin_summary.json()["ratings"]} == {str(item[0]) for item in students}
    director_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=director_headers,
    )
    assert director_summary.status_code == status.HTTP_200_OK
    assert len(director_summary.json()["ratings"]) == 5
    head_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=head_headers,
    )
    assert head_summary.status_code == status.HTTP_200_OK
    assert len(head_summary.json()["ratings"]) == 5
    other_head_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=other_head_headers,
    )
    assert other_head_summary.status_code == status.HTTP_404_NOT_FOUND
    outsider_teacher_summary = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=manager_headers,
    )
    assert outsider_teacher_summary.status_code == status.HTTP_403_FORBIDDEN

    queue = auth_client.get(f"{API_V1_PREFIX}/moderation/queue", headers=manager_headers)
    assert queue.status_code == status.HTTP_200_OK
    pending_ids = {item["id"] for item in queue.json()["teacher_ratings"]}
    assert first.json()["id"] not in pending_ids
    assert fifth.json()["id"] in pending_ids
    reject_no_reason = auth_client.post(
        f"{API_V1_PREFIX}/teacher-ratings/{fifth.json()['id']}/moderate",
        json={"decision": "reject"},
        headers=manager_headers,
    )
    assert reject_no_reason.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert reject_no_reason.json()["error"]["code"] == "moderation_reason_required"
    rejected = auth_client.post(
        f"{API_V1_PREFIX}/teacher-ratings/{fifth.json()['id']}/moderate",
        json={"decision": "reject", "reason": "Не по существу"},
        headers=manager_headers,
    )
    assert rejected.status_code == status.HTTP_200_OK, rejected.text
    assert rejected.json()["comment_status"] == "rejected"
    assert rejected.json()["comment_is_public"] is False
    assert rejected.json()["rating"] == 5
    moderate_again = auth_client.post(
        f"{API_V1_PREFIX}/teacher-ratings/{fifth.json()['id']}/moderate",
        json={"decision": "approve"},
        headers=manager_headers,
    )
    assert moderate_again.status_code == status.HTTP_409_CONFLICT
    assert moderate_again.json()["error"]["code"] == "rating_comment_not_pending"
    moderation_events = _fetch_outbox_events("teacher_rating.moderated")
    matching_events = [event for event in moderation_events if event.get("rating_id") == fifth.json()["id"]]
    assert len(matching_events) == 1
    assert matching_events[0]["decision"] == "reject"
    assert matching_events[0]["reason"] == "Не по существу"
    assert "comment" not in matching_events[0]
    assert "student_id" not in matching_events[0]

    edited_rating = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 4},
        headers=student_one_headers,
    )
    assert edited_rating.status_code == status.HTTP_200_OK, edited_rating.text
    assert edited_rating.json()["rating"] == 4
    assert edited_rating.json()["comment"] == "Отличный преподаватель"
    assert edited_rating.json()["comment_status"] == "approved"
    assert edited_rating.json()["comment_is_public"] is True
    changed_comment = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 4, "comment": "Обновлённый комментарий"},
        headers=student_one_headers,
    )
    assert changed_comment.status_code == status.HTTP_200_OK
    assert changed_comment.json()["comment_status"] == "pending"
    assert changed_comment.json()["comment_is_public"] is False

    drop = auth_client.post(
        f"{API_V1_PREFIX}/groups/{group['id']}/students/{student_one_id}/drop",
        headers=admin_headers,
    )
    assert drop.status_code == status.HTTP_200_OK
    preserved = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        headers=student_one_headers,
    )
    assert preserved.status_code == status.HTTP_200_OK
    assert preserved.json()["rating"] == 4
    update_after_drop = auth_client.put(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating",
        json={"rating": 3},
        headers=student_one_headers,
    )
    assert update_after_drop.status_code == status.HTTP_200_OK
    assert update_after_drop.json()["rating"] == 3
    summary_after = auth_client.get(
        f"{API_V1_PREFIX}/teachers/{teacher_id}/rating-summary",
        headers=teacher_headers,
    )
    assert summary_after.status_code == status.HTTP_200_OK
    assert summary_after.json()["ratings_count"] == 5
    assert summary_after.json()["approved_comments"] == []
    assert director_id and manager_id
