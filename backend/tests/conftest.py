"""
Общие настройки и фикстуры интеграционных тестов StudyHub.
"""

import asyncio
import os
from collections.abc import Iterator

import asyncpg
import pytest
from fastapi.testclient import TestClient
from redis import Redis

from tests.consts import (
    TEST_BRANCH_NAME_PATTERN,
    TEST_COURSE_SLUG_PATTERN,
    TEST_DATABASE_DSN,
    TEST_DATABASE_URL,
    TEST_ENV_DEFAULTS,
    TEST_REDIS_URL,
    TEST_UPLOAD_DIR,
    TEST_USER_EMAIL_PATTERN,
)

for env_name, env_value in TEST_ENV_DEFAULTS.items():
    os.environ.setdefault(env_name, env_value)

TEST_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("DATABASE_URL", TEST_DATABASE_URL)
os.environ.setdefault("REDIS_URL", TEST_REDIS_URL)
os.environ.setdefault("UPLOAD_DIR", str(TEST_UPLOAD_DIR))


def _clear_auth_redis(redis_conn: Redis) -> None:
    """Удаляет ключи refresh-сессий и rate limit из тестового Redis."""
    keys: list[str] = []

    for pattern in ("refresh:*", "rl:*", "catalog:*", "idempotency:*", "telegram:link:*"):
        keys.extend(str(key) for key in redis_conn.scan_iter(match=pattern))

    if keys:
        redis_conn.delete(*keys)


def _cleanup_test_data() -> None:
    """Удаляет тестовые филиалы, группы, курсы, события и пользователей из тестовой БД."""

    async def cleanup() -> None:
        connection = await asyncpg.connect(TEST_DATABASE_DSN)

        try:
            await connection.execute(
                "DELETE FROM outbox_events WHERE payload->>'branch_id' IN "
                "(SELECT id::text FROM branches WHERE name LIKE $1)",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute(
                "DELETE FROM outbox_events WHERE payload->>'group_id' IN "
                "(SELECT id::text FROM groups WHERE branch_id IN "
                "(SELECT id FROM branches WHERE name LIKE $1))",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute(
                "DELETE FROM groups WHERE branch_id IN (SELECT id FROM branches WHERE name LIKE $1)",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute("DELETE FROM leads WHERE email LIKE $1", TEST_USER_EMAIL_PATTERN)
            await connection.execute(
                "DELETE FROM payroll_accruals WHERE branch_id IN (SELECT id FROM branches WHERE name LIKE $1)",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute(
                "DELETE FROM payroll_periods WHERE branch_id IN (SELECT id FROM branches WHERE name LIKE $1)",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute(
                "DELETE FROM manager_rules WHERE branch_id IN (SELECT id FROM branches WHERE name LIKE $1)",
                TEST_BRANCH_NAME_PATTERN,
            )
            await connection.execute(
                "DELETE FROM teacher_rates WHERE teacher_id IN (SELECT id FROM users WHERE email LIKE $1) "
                "OR course_id IN (SELECT id FROM courses WHERE slug LIKE $2)",
                TEST_USER_EMAIL_PATTERN,
                TEST_COURSE_SLUG_PATTERN,
            )
            await connection.execute(
                "DELETE FROM payments WHERE invoice_id IN "
                "(SELECT id FROM invoices WHERE student_id IN (SELECT id FROM users WHERE email LIKE $1))",
                TEST_USER_EMAIL_PATTERN,
            )
            await connection.execute(
                "DELETE FROM invoices WHERE student_id IN (SELECT id FROM users WHERE email LIKE $1)",
                TEST_USER_EMAIL_PATTERN,
            )
            await connection.execute(
                "DELETE FROM subscription_ledger WHERE subscription_id IN "
                "(SELECT id FROM subscriptions WHERE student_id IN (SELECT id FROM users WHERE email LIKE $1))",
                TEST_USER_EMAIL_PATTERN,
            )
            await connection.execute(
                "DELETE FROM subscriptions WHERE student_id IN (SELECT id FROM users WHERE email LIKE $1)",
                TEST_USER_EMAIL_PATTERN,
            )
            await connection.execute(
                "DELETE FROM outbox_events WHERE payload->>'course_id' IN "
                "(SELECT id::text FROM courses WHERE slug LIKE $1)",
                TEST_COURSE_SLUG_PATTERN,
            )
            await connection.execute(
                "DELETE FROM reviews WHERE course_id IN (SELECT id FROM courses WHERE slug LIKE $1)",
                TEST_COURSE_SLUG_PATTERN,
            )
            await connection.execute(
                "DELETE FROM teacher_ratings WHERE teacher_id IN (SELECT id FROM users WHERE email LIKE $1) "
                "OR student_id IN (SELECT id FROM users WHERE email LIKE $1)",
                TEST_USER_EMAIL_PATTERN,
            )
            await connection.execute(
                "DELETE FROM courses WHERE slug LIKE $1",
                TEST_COURSE_SLUG_PATTERN,
            )
            await connection.execute("DELETE FROM branches WHERE name LIKE $1", TEST_BRANCH_NAME_PATTERN)
            await connection.execute("DELETE FROM users WHERE email LIKE $1", TEST_USER_EMAIL_PATTERN)
        finally:
            await connection.close()

    asyncio.run(cleanup())


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """Создаёт единый TestClient с запущенным lifespan приложения на сессию тестов."""
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_client(client: TestClient) -> Iterator[TestClient]:
    """Очищает Redis, cookie и тестовых пользователей до и после теста."""
    redis_conn: Redis = Redis.from_url(TEST_REDIS_URL, decode_responses=True)
    _clear_auth_redis(redis_conn)
    client.cookies.clear()
    yield client
    client.cookies.clear()
    _clear_auth_redis(redis_conn)
    redis_conn.close()
    _cleanup_test_data()
