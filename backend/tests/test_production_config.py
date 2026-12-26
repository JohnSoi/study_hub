"""
Тесты production-валидации секретов в `Settings`.
"""

from typing import Any

import pytest
from pydantic import ValidationError

from app.core.config import Settings

STRONG_JWT_SECRET: str = "j7Yq0kP2nW5vR9xL3mB6cF8hJ1sT4dG0"
STRONG_IP_SALT: str = "Q2wE5rT8yU1iO4pA7sD0fG3hJ6kL9zX2"
STRONG_FIELD_KEY: str = "vB4nM7qW1eR5tY8uI2oP6aS0dF3gH9jK1lZ4xC7vB0n="
STRONG_POSTGRES_PASSWORD: str = "DbP7wQ2mN5xR8tY1"
STRONG_GRAFANA_PASSWORD: str = "Gr4fA9nA2dM7pS1xQ"


def _production_kwargs(**overrides: Any) -> dict[str, Any]:
    """Возвращает валидный набор секретов production с переопределениями."""
    values: dict[str, Any] = {
        "environment": "production",
        "jwt_secret_key": STRONG_JWT_SECRET,
        "ip_hash_salt": STRONG_IP_SALT,
        "field_encryption_key": STRONG_FIELD_KEY,
        "postgres_password": STRONG_POSTGRES_PASSWORD,
        "grafana_admin_password": "",
    }
    values.update(overrides)
    return values


def test_development_allows_default_dev_secrets() -> None:
    """Проверяет, что development использует dev-значения без строгой проверки."""
    dev_settings = Settings(environment="development")

    assert dev_settings.environment == "development"
    assert dev_settings.jwt_secret_key


def test_production_accepts_strong_secrets_and_optional_grafana_password() -> None:
    """Проверяет успешную production-валидацию с сильными секретами."""
    without_grafana = Settings(**_production_kwargs())
    with_grafana = Settings(
        **_production_kwargs(grafana_admin_password=STRONG_GRAFANA_PASSWORD),
    )

    assert without_grafana.environment == "production"
    assert with_grafana.grafana_admin_password == STRONG_GRAFANA_PASSWORD


@pytest.mark.parametrize(
    ("field_name", "bad_value"),
    [
        ("jwt_secret_key", ""),
        ("jwt_secret_key", "short-jwt-value"),
        ("jwt_secret_key", "change-me-super-secret-jwt-key-at-least-32-bytes"),
        ("ip_hash_salt", ""),
        ("ip_hash_salt", "short-salt"),
        ("ip_hash_salt", "change-me-random-salt-for-ip-hashing"),
        ("field_encryption_key", ""),
        ("field_encryption_key", "placeholder-key-value"),
        ("field_encryption_key", "studyhub-field-key"),
        ("postgres_password", ""),
        ("postgres_password", "short-db-pass"),
        ("postgres_password", "123456789012345"),
        ("postgres_password", "studyhub-studyhub"),
        ("grafana_admin_password", "short-grafana"),
        ("grafana_admin_password", "change-me-grafana-password"),
        ("grafana_admin_password", "secret"),
    ],
)
def test_production_rejects_missing_short_and_placeholder_secrets(
    field_name: str,
    bad_value: str,
) -> None:
    """Проверяет отклонение пустых, коротких и шаблонных секретов в production."""
    kwargs: dict[str, Any] = _production_kwargs(**{field_name: bad_value})

    with pytest.raises(ValidationError) as exc_info:
        Settings(**kwargs)

    message: str = str(exc_info.value)
    assert field_name.upper() in message


def test_production_validation_error_does_not_leak_secret_values() -> None:
    """Проверяет, что текст ошибки production-валидации не содержит значения секретов."""
    jwt_marker: str = "LeakJwtValue"
    pg_marker: str = "LeakPgValue"

    with pytest.raises(ValidationError) as exc_info:
        Settings(
            **_production_kwargs(
                jwt_secret_key=jwt_marker,
                postgres_password=pg_marker,
            ),
        )

    message: str = str(exc_info.value)
    assert "JWT_SECRET_KEY" in message
    assert "POSTGRES_PASSWORD" in message
    assert jwt_marker not in message
    assert pg_marker not in message
    safe_errors: str = repr(exc_info.value.errors(include_input=False))
    assert jwt_marker not in safe_errors
    assert pg_marker not in safe_errors
