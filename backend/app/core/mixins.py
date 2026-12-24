"""
Общие миксины колонок ORM-моделей StudyHub.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Uuid, func, text
from sqlalchemy.orm import Mapped, mapped_column


class UUIDPrimaryKeyMixin:
    """
    Миксин первичного ключа UUID с генерацией на стороне Python и PostgreSQL.

    Notes:
        Значение по умолчанию в БД — `gen_random_uuid()`, в Python — `uuid4()`.

    Examples:
        >>> class Item(UUIDPrimaryKeyMixin, Base):
        ...     __tablename__ = "items"
    """

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )


class TimestampMixin:
    """
    Миксин меток создания и изменения записи в UTC.

    Notes:
        `created_at` заполняется при вставке, `updated_at` — при вставке
        и обновлении через SQLAlchemy.

    Examples:
        >>> class Note(TimestampMixin, Base):
        ...     __tablename__ = "notes"
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
