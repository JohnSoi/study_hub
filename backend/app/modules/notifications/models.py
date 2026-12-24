"""
ORM-модели transactional outbox, предпочтений уведомлений и привязок Telegram.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.notifications.types import NotificationChannel, OutboxStatus


class OutboxEvent(UUIDPrimaryKeyMixin, Base):
    """
    Доменное событие для асинхронной доставки уведомлений через outbox.

    Attributes:
        event_type: Тип доменного события уведомлений.
        payload: Полезная нагрузка события без ПД (JSONB).
        status: Статус доставки outbox-события.
        attempts: Количество попыток доставки события.
        available_at: Время доступности события воркеру (UTC).
        created_at: Время создания записи (UTC).
        processed_at: Время успешной обработки события (UTC).
        last_error: Текст последней ошибки обработки события.
        id: Первичный ключ записи (UUID).

    Notes:
        Записывается в той же транзакции, что и изменение данных. Payload
        не должен содержать персональные данные и секреты.

    Examples:
        >>> OutboxEvent.__tablename__
        'outbox_events'
    """

    __tablename__ = "outbox_events"

    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'pending'"))
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint(build_enum_check("status", OutboxStatus), name="status_valid"),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
        Index("ix_outbox_events_status_available_at", "status", "available_at"),
    )


class NotificationPreference(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Предпочтение пользователя по каналу доставки для типа события.

    Attributes:
        user_id: UUID пользователя.
        event_type: Тип доменного события уведомлений.
        channel: Канал доставки уведомления (push/email/telegram).
        enabled: Признак включённости флага или предпочтения.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Уникально по тройке `(user_id, event_type, channel)`; обязательные
        уведомления не отключаются сервисом независимо от значения.

    Examples:
        >>> NotificationPreference.__tablename__
        'notification_preferences'
    """

    __tablename__ = "notification_preferences"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    channel: Mapped[str] = mapped_column(String(16), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "event_type",
            "channel",
            name="uq_notification_preferences_user_event_channel",
        ),
        CheckConstraint(build_enum_check("channel", NotificationChannel), name="channel_valid"),
    )


class TelegramLink(UUIDPrimaryKeyMixin, Base):
    """
    Привязка аккаунта пользователя к чату Telegram-бота.

    Attributes:
        user_id: UUID пользователя.
        chat_id: Идентификатор чата Telegram-бота.
        linked_at: Время привязки Telegram-чата (UTC).
        unlinked_at: Время отвязки Telegram-чата (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Активная привязка одна на пользователя и один чат; повторная привязка
        после отвязки создаёт новую запись.

    Examples:
        >>> TelegramLink.__tablename__
        'telegram_links'
    """

    __tablename__ = "telegram_links"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chat_id: Mapped[str] = mapped_column(String(64), nullable=False)
    linked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    unlinked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index(
            "uq_telegram_links_active_user",
            "user_id",
            unique=True,
            postgresql_where=text("unlinked_at IS NULL"),
        ),
        Index(
            "uq_telegram_links_active_chat",
            "chat_id",
            unique=True,
            postgresql_where=text("unlinked_at IS NULL"),
        ),
    )


__all__ = ["NotificationPreference", "OutboxEvent", "TelegramLink"]
