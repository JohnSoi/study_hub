"""
Юнит-тесты криптографического ядра: Argon2id, JWT, API-ключи, IP-хэш и шифрование.
"""

from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

import jwt
import pytest

from app.core import (
    ConfigurationError,
    FieldEncryptionError,
    InvalidIpAddressError,
    InvalidTokenError,
    TokenType,
    create_access_token,
    create_api_key_material,
    create_refresh_token,
    decode_token,
    decrypt_field,
    encrypt_field,
    extract_api_key_prefix,
    generate_api_key,
    generate_field_encryption_key,
    hash_api_key,
    hash_ip,
    hash_password,
    hash_password_sync,
    hash_token,
    is_valid_api_key_format,
    settings,
    verify_dummy_password,
    verify_password,
    verify_password_or_dummy,
    verify_password_sync,
)


def test_argon2id_hash_and_verify_sync() -> None:
    """Проверяет синхронное хэширование и проверку пароля Argon2id."""
    password: str = "correct-horse-battery"
    password_hash: str = hash_password_sync(password)

    assert password_hash.startswith("$argon2id$")
    assert password_hash != password
    assert verify_password_sync(password, password_hash) is True
    assert verify_password_sync("wrong-password-12345", password_hash) is False
    assert verify_password_sync(password, "not-a-valid-hash") is False


async def test_argon2id_async_and_dummy_verification() -> None:
    """Проверяет асинхронные обёртки Argon2id и dummy-проверку."""
    password: str = "another-valid-password"
    password_hash: str = await hash_password(password)

    assert await verify_password(password, password_hash) is True
    assert await verify_password("invalid-password-value", password_hash) is False
    assert await verify_dummy_password("some-password") is False
    assert await verify_password_or_dummy(password, None) is False
    assert await verify_password_or_dummy(password, password_hash) is True


def test_access_token_claims_and_decode() -> None:
    """Проверяет claims access-токена и его декодирование."""
    user_id = uuid4()
    token: str = create_access_token(user_id, family_id="fam-1", device_id="device-1")
    payload = decode_token(token, expected_type=TokenType.ACCESS)

    assert payload.sub == user_id
    assert payload.type == "access"
    assert payload.fam == "fam-1"
    assert payload.did == "device-1"
    assert payload.jti
    assert payload.exp > payload.iat


def test_refresh_token_decode_and_type_mismatch() -> None:
    """Проверяет refresh-токен и отклонение неверного ожидаемого типа."""
    user_id = uuid4()
    token: str = create_refresh_token(user_id)

    payload = decode_token(token)
    assert payload.type == "refresh"
    assert payload.sub == user_id

    with pytest.raises(InvalidTokenError):
        decode_token(token, expected_type=TokenType.ACCESS)


def test_tampered_expired_and_malformed_tokens_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет отклонение поддельного, просроченного и повреждённого токенов."""
    user_id = uuid4()
    token: str = create_access_token(user_id)

    with pytest.raises(InvalidTokenError):
        decode_token(f"{token}broken")

    with pytest.raises(InvalidTokenError):
        decode_token("not-a-jwt")

    monkeypatch.setattr(settings, "access_token_expire_minutes", -1)
    expired_token: str = create_access_token(user_id)

    with pytest.raises(InvalidTokenError):
        decode_token(expired_token)


def test_token_without_required_claim_rejected() -> None:
    """Проверяет отклонение токена без обязательных claims."""
    now: int = int(datetime.now(UTC).timestamp())
    token: str = jwt.encode(
        {"sub": str(uuid4()), "type": "access", "iat": now, "exp": now + 60},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(InvalidTokenError):
        decode_token(token)


def test_api_key_generation_and_hashing() -> None:
    """Проверяет формат API-ключа, префикс и SHA-256-хэш."""
    material = create_api_key_material()

    assert material.plain_key.startswith(settings.api_key_prefix)
    assert len(material.plain_key) == len(settings.api_key_prefix) + settings.api_key_random_part_length
    assert is_valid_api_key_format(material.plain_key) is True
    assert material.prefix == extract_api_key_prefix(material.plain_key)
    assert len(material.prefix) == settings.api_key_display_length
    assert material.key_hash == hash_api_key(material.plain_key)
    assert len(material.key_hash) == 64
    assert material.key_hash != material.plain_key


def test_api_key_validation_rejects_bad_formats() -> None:
    """Проверяет отклонение ключей с неверным префиксом, длиной и символами."""
    key: str = generate_api_key()

    assert is_valid_api_key_format(key) is True
    assert is_valid_api_key_format("bad_" + "a" * settings.api_key_random_part_length) is False
    assert is_valid_api_key_format(key[:-1]) is False
    assert is_valid_api_key_format(f"{settings.api_key_prefix}{'!' * settings.api_key_random_part_length}") is False


def test_hash_token_is_deterministic_sha256() -> None:
    """Проверяет детерминированность SHA-256-хэша токена."""
    assert hash_token("token-value") == hash_token("token-value")
    assert len(hash_token("token-value")) == 64
    assert hash_token("token-value") != hash_token("token-value-2")


def test_hash_ip_salted_daily_and_normalized() -> None:
    """Проверяет суточную соль, нормализацию IPv6 и стабильность хэша IP."""
    first: str = hash_ip("203.0.113.10", day=date(2026, 1, 1))
    same: str = hash_ip("203.0.113.10", day=date(2026, 1, 1))
    next_day: str = hash_ip("203.0.113.10", day=date(2026, 1, 2))
    other: str = hash_ip("203.0.113.11", day=date(2026, 1, 1))
    ipv6_full: str = hash_ip("2001:0db8:0000:0000:0000:0000:0000:0001", day=date(2026, 1, 1))
    ipv6_short: str = hash_ip("2001:db8::1", day=date(2026, 1, 1))

    assert len(first) == 64
    assert first == same
    assert first != next_day
    assert first != other
    assert ipv6_full == ipv6_short
    assert "203.0.113.10" not in first


def test_hash_ip_rejects_invalid_address() -> None:
    """Проверяет исключение для некорректного IP-адреса."""
    with pytest.raises(InvalidIpAddressError):
        hash_ip("not-an-ip")


def test_field_encryption_roundtrip_and_errors() -> None:
    """Проверяет шифрование/расшифровку поля и безопасные ошибки."""
    key: str = generate_field_encryption_key()
    value: str = "+7 900 123-45-67"

    first_token: str = encrypt_field(value, key=key)
    second_token: str = encrypt_field(value, key=key)

    assert first_token != value
    assert first_token != second_token
    assert decrypt_field(first_token, key=key) == value
    assert decrypt_field(second_token, key=key) == value

    with pytest.raises(FieldEncryptionError):
        decrypt_field(first_token, key=generate_field_encryption_key())

    with pytest.raises(FieldEncryptionError):
        decrypt_field("not-a-token", key=key)


def test_field_encryption_uses_settings_key_and_requires_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет использование ключа из настроек и ошибку при его отсутствии."""
    monkeypatch.setattr(settings, "field_encryption_key", "")
    with pytest.raises(ConfigurationError):
        encrypt_field("value")

    monkeypatch.setattr(settings, "field_encryption_key", generate_field_encryption_key())
    token: str = encrypt_field("value")

    assert decrypt_field(token) == "value"


def test_token_expiration_uses_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет, что TTL access-токена берётся из настроек."""
    monkeypatch.setattr(settings, "access_token_expire_minutes", 1)
    token: str = create_access_token(uuid4())
    payload = decode_token(token)
    lifetime_seconds: int = payload.exp - payload.iat

    assert lifetime_seconds == 60
    assert payload.exp - payload.iat < int(timedelta(minutes=2).total_seconds())
