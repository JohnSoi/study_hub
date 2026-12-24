"""
ORM-модели пользователей, устройств, API-ключей и токенов календаря.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UserRole, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.identity.types import DevicePlatform


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Пользователь StudyHub с единственной основной ролью.

    Attributes:
        email: Email пользователя (уникален без учёта регистра).
        password_hash: Argon2id-хэш пароля пользователя.
        role: Основная роль пользователя.
        full_name: Полное имя пользователя.
        locale: Локаль перевода или пользователя (ru/en).
        is_active: Признак активности записи.
        has_all_branches: Признак доступа ко всем филиалам (admin).
        mfa_enabled: Признак включения MFA.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Email хранится в оригинальном регистре, но уникальность обеспечивается
        функциональным индексом по `lower(email)`. Пароль хранится только хэшем.

    Examples:
        >>> User.__tablename__
        'users'
    """

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    locale: Mapped[str] = mapped_column(String(8), nullable=False, server_default=text("'ru'"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    has_all_branches: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))

    __table_args__ = (
        CheckConstraint(build_enum_check("role", UserRole), name="role_valid"),
        Index("uq_users_email_lower", func.lower(email), unique=True),
    )


class UserDevice(UUIDPrimaryKeyMixin, Base):
    """
    Зарегистрированное мобильное или web-устройство пользователя.

    Attributes:
        user_id: UUID пользователя.
        platform: Платформа устройства (android/ios/web).
        device_id: Уникальный идентификатор устройства клиента.
        fcm_token: Токен Firebase Cloud Messaging устройства.
        app_version: Версия клиента устройства.
        created_at: Время создания записи (UTC).
        last_seen_at: Время последней активности устройства (UTC).
        revoked_at: Время отзыва (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        `device_id` уникален; отзыв устройства фиксируется полем `revoked_at`.

    Examples:
        >>> UserDevice.__tablename__
        'user_devices'
    """

    __tablename__ = "user_devices"
    __table_args__ = (
        UniqueConstraint("device_id", name="uq_user_devices_device_id"),
        CheckConstraint(build_enum_check("platform", DevicePlatform), name="platform_valid"),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(String(16), nullable=False)
    device_id: Mapped[str] = mapped_column(String(128), nullable=False)
    fcm_token: Mapped[str | None] = mapped_column(String(512), nullable=True)
    app_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ApiKey(UUIDPrimaryKeyMixin, Base):
    """
    API-ключ владельца с наборами scopes, сроком действия и признаком отзыва.

    Attributes:
        owner_id: UUID владельца API-ключа.
        name: Название API-ключа для списка.
        prefix: Отображаемый префикс API-ключа.
        key_hash: SHA-256-хэш API-ключа.
        scopes: Разрешённые scopes API-ключа (JSON-массив).
        expires_at: Время истечения срока действия (UTC).
        is_revoked: Признак отзыва API-ключа.
        created_at: Время создания записи (UTC).
        last_used_at: Время последнего использования ключа (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Хранится только SHA-256-хэш открытого ключа и отображаемый префикс.

    Examples:
        >>> ApiKey.__tablename__
        'api_keys'
    """

    __tablename__ = "api_keys"
    __table_args__ = (
        UniqueConstraint("key_hash", name="uq_api_keys_key_hash"),
        CheckConstraint("jsonb_typeof(scopes) = 'array'", name="scopes_array_valid"),
    )

    owner_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    prefix: Mapped[str] = mapped_column(String(32), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    scopes: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CalendarFeedToken(UUIDPrimaryKeyMixin, Base):
    """
    Персональный токен iCal-подписки на календарь пользователя.

    Attributes:
        user_id: UUID пользователя.
        token_hash: SHA-256-хэш токена.
        expires_at: Время истечения срока действия (UTC).
        created_at: Время создания записи (UTC).
        revoked_at: Время отзыва (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        В БД хранится только SHA-256-хэш токена; токен может быть отозван.

    Examples:
        >>> CalendarFeedToken.__tablename__
        'calendar_feed_tokens'
    """

    __tablename__ = "calendar_feed_tokens"
    __table_args__ = (UniqueConstraint("token_hash", name="uq_calendar_feed_tokens_token_hash"),)

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


__all__ = ["ApiKey", "CalendarFeedToken", "User", "UserDevice"]
