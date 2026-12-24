"""
ORM-модель лида (заявки) до зачисления студента.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, CreatedVia, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.crm.types import LeadSource, LeadStatus


class Lead(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Заявка на обучение из публичной формы или от менеджера.

    Attributes:
        name: Название или имя сущности.
        phone: Телефон (в лидах хранится в зашифрованном виде).
        email: Email из заявки.
        source: Источник заявки (site/manager/referral/other).
        course_id: UUID курса.
        branch_id: UUID филиала.
        status: Статус лида в воронке.
        assigned_manager_id: UUID назначенного менеджера лида.
        student_id: UUID студента.
        group_id: UUID группы.
        comment: Комментарий менеджера по лиду.
        created_via: Источник создания (web/api/mcp/cli/system).
        anonymized_at: Время обезличивания данных лида (UTC).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Поле `phone` хранит шифротекст (Fernet), а не открытый номер.
        Персональные данные обезличиваются через `LEAD_RETENTION_DAYS`
        после статусов `rejected`/`lost` (отметка `anonymized_at`).

    Examples:
        >>> Lead.__tablename__
        'leads'
    """

    __tablename__ = "leads"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    source: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'site'"))
    course_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("courses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    branch_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("branches.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'new'"))
    assigned_manager_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    student_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    group_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("groups.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_via: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'web'"))
    anonymized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(build_enum_check("source", LeadSource), name="source_valid"),
        CheckConstraint(build_enum_check("status", LeadStatus), name="status_valid"),
        CheckConstraint(build_enum_check("created_via", CreatedVia), name="created_via_valid"),
        Index("ix_leads_branch_status", "branch_id", "status"),
    )


__all__ = ["Lead"]
