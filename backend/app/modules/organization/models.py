"""
ORM-модели филиалов, доступа сотрудников к филиалам и feature-флагов.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.organization.types import StaffAccessLevel


class Branch(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Филиал учебного центра или онлайн-площадка.

    Attributes:
        name: Название филиала.
        city: Город филиала (может отсутствовать у онлайн-площадки).
        address: Адрес филиала.
        phone: Контактный телефон филиала.
        email: Контактный email филиала.
        timezone: Часовой пояс филиала (IANA).
        currency: Код валюты ISO 4217.
        is_online: Признак онлайн-площадки.
        is_public: Признак показа филиала на сайте.
        closes_at: Время закрытия филиала (UTC); NULL — открыт.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        `closes_at` задаёт время закрытия в UTC; закрытый филиал не принимает
        новые группы, преподавателей, зачисления и переводы.

    Examples:
        >>> Branch.__tablename__
        'branches'
    """

    __tablename__ = "branches"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    address: Mapped[str | None] = mapped_column(String(300), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    is_online: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    closes_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        CheckConstraint("is_online OR city IS NOT NULL", name="city_required_offline"),
    )


class StaffBranchAccess(UUIDPrimaryKeyMixin, Base):
    """
    Назначение сотрудника в филиал с уровнем доступа и признаком удалённой работы.

    Attributes:
        user_id: UUID пользователя.
        branch_id: UUID филиала.
        access_level: Уровень доступа к филиалу (view/manage).
        is_remote: Признак удалённой работы сотрудника в филиале.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Пара `(user_id, branch_id)` уникальна; уровни — `view` и `manage`.

    Examples:
        >>> StaffBranchAccess.__tablename__
        'staff_branch_access'
    """

    __tablename__ = "staff_branch_access"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    access_level: Mapped[str] = mapped_column(String(16), nullable=False)
    is_remote: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        UniqueConstraint("user_id", "branch_id", name="uq_staff_branch_access_user_branch"),
        CheckConstraint(build_enum_check("access_level", StaffAccessLevel), name="access_level_valid"),
    )


class BranchFeature(UUIDPrimaryKeyMixin, Base):
    """
    Feature-флаг, включённый или выключенный для конкретного филиала.

    Attributes:
        branch_id: UUID филиала.
        feature_key: Ключ feature-флага филиала.
        enabled: Признак включённости флага или предпочтения.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Пара `(branch_id, feature_key)` уникальна.

    Examples:
        >>> BranchFeature.__tablename__
        'branch_features'
    """

    __tablename__ = "branch_features"

    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    feature_key: Mapped[str] = mapped_column(String(64), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (UniqueConstraint("branch_id", "feature_key", name="uq_branch_features_branch_feature"),)


__all__ = ["Branch", "BranchFeature", "StaffBranchAccess"]
