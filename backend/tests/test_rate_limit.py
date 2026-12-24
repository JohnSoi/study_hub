"""
Тесты rate limiting: заголовки лимита, 429 и Retry-After на auth-эндпоинтах.
"""

from uuid import uuid4

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX, RateLimitResult, settings
from tests.consts import (
    TEST_HEADER_LIMIT,
    TEST_HEADER_REMAINING,
    TEST_HEADER_RESET,
    TEST_HEADER_RETRY_AFTER,
    TEST_PASSWORD,
)


def test_rate_limit_result_build_headers() -> None:
    """Проверяет формирование заголовков лимита для отказа и успешного запроса."""
    rejected: RateLimitResult = RateLimitResult(
        allowed=False,
        limit=5,
        remaining=0,
        reset=1_800_000_000,
        retry_after=17,
    )
    rejected_headers: dict[str, str] = rejected.build_headers()
    allowed: RateLimitResult = RateLimitResult(
        allowed=True,
        limit=5,
        remaining=4,
        reset=1_800_000_000,
    )
    allowed_headers: dict[str, str] = allowed.build_headers()

    assert rejected_headers == {
        TEST_HEADER_LIMIT: "5",
        TEST_HEADER_REMAINING: "0",
        TEST_HEADER_RESET: "1800000000",
        TEST_HEADER_RETRY_AFTER: "17",
    }
    assert TEST_HEADER_RETRY_AFTER not in allowed_headers
    assert allowed_headers[TEST_HEADER_REMAINING] == "4"


def test_auth_endpoints_share_rate_limit_headers_and_return_429(
    auth_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет общий лимит `rl:auth`, заголовки на `201`/`401`/`429` и `Retry-After`."""
    monkeypatch.setattr(settings, "auth_rate_limit", 2)
    monkeypatch.setattr(settings, "auth_rate_window_seconds", 60)
    email: str = f"test-{uuid4().hex}@example.com"
    register_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/register",
        json={"email": email, "password": TEST_PASSWORD, "full_name": "Тестовый Студент"},
    )
    login_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": "wrong-password-value"},
    )
    refresh_response = auth_client.post(f"{API_V1_PREFIX}/auth/refresh")

    assert register_response.status_code == status.HTTP_201_CREATED
    assert register_response.headers[TEST_HEADER_LIMIT] == "2"
    assert register_response.headers[TEST_HEADER_REMAINING] == "1"
    assert TEST_HEADER_RESET in register_response.headers
    assert TEST_HEADER_RETRY_AFTER not in register_response.headers
    assert login_response.status_code == status.HTTP_401_UNAUTHORIZED
    assert login_response.headers[TEST_HEADER_LIMIT] == "2"
    assert login_response.headers[TEST_HEADER_REMAINING] == "0"
    assert TEST_HEADER_RESET in login_response.headers
    assert refresh_response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert int(refresh_response.headers[TEST_HEADER_RETRY_AFTER]) >= 1
    assert refresh_response.headers[TEST_HEADER_LIMIT] == "2"
    assert refresh_response.headers[TEST_HEADER_REMAINING] == "0"
    assert TEST_HEADER_RESET in refresh_response.headers
    payload: dict[str, object] = refresh_response.json()
    error: dict[str, object] = payload["error"]  # type: ignore[assignment]
    assert error["code"] == "rate_limit_exceeded"
