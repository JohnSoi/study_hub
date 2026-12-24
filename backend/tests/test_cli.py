"""
Тесты CLI `create_admin`.
"""

import asyncio
import subprocess
import sys
from typing import Any
from uuid import uuid4

import asyncpg
from fastapi import status
from fastapi.testclient import TestClient

from app.core import API_V1_PREFIX
from tests.consts import TEST_BACKEND_DIR, TEST_DATABASE_DSN, TEST_PASSWORD


def _unique_email() -> str:
    """Возвращает уникальный тестовый email администратора."""
    return f"test-admin-{uuid4().hex}@example.com"


async def _fetch_user_row(email: str) -> dict[str, Any] | None:
    """Читает данные созданного пользователя из тестовой БД."""
    connection = await asyncpg.connect(TEST_DATABASE_DSN)

    try:
        row = await connection.fetchrow(
            "SELECT role, has_all_branches, is_active, password_hash FROM users WHERE email = $1",
            email,
        )
    finally:
        await connection.close()

    return dict(row) if row is not None else None


def _run_cli(email: str, password: str) -> subprocess.CompletedProcess[str]:
    """Запускает `python -m app.cli create_admin` в отдельном процессе."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "app.cli",
            "create_admin",
            "--email",
            email,
            "--password",
            password,
            "--full-name",
            "Тестовый Администратор",
        ],
        cwd=TEST_BACKEND_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=60,
    )


def test_cli_create_admin_creates_admin_account(auth_client: TestClient) -> None:
    """Проверяет создание администратора CLI, вход в него и отказ при дубле."""
    email: str = _unique_email()
    result = _run_cli(email, TEST_PASSWORD)

    assert result.returncode == 0
    row = asyncio.run(_fetch_user_row(email))
    assert row is not None
    assert row["role"] == "admin"
    assert row["has_all_branches"] is True
    assert row["is_active"] is True
    assert str(row["password_hash"]).startswith("$argon2id$")
    login_response = auth_client.post(
        f"{API_V1_PREFIX}/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    assert login_response.status_code == status.HTTP_200_OK
    access_token: str = login_response.json()["access_token"]
    me_response = auth_client.get(
        f"{API_V1_PREFIX}/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_response.status_code == status.HTTP_200_OK
    assert me_response.json()["role"] == "admin"
    duplicate = _run_cli(email, TEST_PASSWORD)

    assert duplicate.returncode == 1
    assert TEST_PASSWORD not in duplicate.stderr


def test_cli_create_admin_rejects_short_password(auth_client: TestClient) -> None:
    """Проверяет отказ CLI при слишком коротком пароле."""
    email: str = _unique_email()
    result = _run_cli(email, "short-password")

    assert result.returncode == 1
    assert asyncio.run(_fetch_user_row(email)) is None
