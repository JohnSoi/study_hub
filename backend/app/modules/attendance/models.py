"""
ORM-модели посещаемости занятий и записей на отработки.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.attendance.types import AttendanceStatus, MakeupStatus


class Attendance(UUIDPrimaryKeyMixin, Base):
    """
    Отметка посещаемости студента на конкретном занятии.

    Attributes:
        lesson_id: UUID занятия.
        student_id: UUID студента.
        status: Статус сущности.
        comment: Комментарий к отметке посещаемости.
        marked_by: UUID пользователя, выставившего отметку.
        marked_at: Время выставления отметки посещаемости (UTC).
        charged: Признак списания занятия с абонемента.
        id: Первичный ключ записи (UUID).

    Notes:
        Пара `(lesson_id, student_id)` уникальна; `charged` фиксирует, было ли
        занятие списано с абонемента.

    Examples:
        >>> Attendance.__tablename__
        'attendance'
    """

    __tablename__ = "attendance"

    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    marked_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    marked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    charged: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))

    __table_args__ = (
        UniqueConstraint("lesson_id", "student_id", name="uq_attendance_lesson_student"),
        CheckConstraint(build_enum_check("status", AttendanceStatus), name="status_valid"),
    )


class MakeupBooking(UUIDPrimaryKeyMixin, Base):
    """
    Запись студента на отработку пропущенного занятия.

    Attributes:
        missed_attendance_id: UUID пропущенного занятия (отметки).
        target_lesson_id: UUID занятия, выбранного для отработки.
        student_id: UUID студента.
        status: Статус сущности.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        cancelled_at: Время отмены записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Один пропуск допускает только одну отработку (`missed_attendance_id` UNIQUE).

    Examples:
        >>> MakeupBooking.__tablename__
        'makeup_bookings'
    """

    __tablename__ = "makeup_bookings"

    missed_attendance_id: Mapped[UUID] = mapped_column(
        ForeignKey("attendance.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'booked'"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint("missed_attendance_id", name="uq_makeup_bookings_missed_attendance"),
        CheckConstraint(build_enum_check("status", MakeupStatus), name="status_valid"),
    )


__all__ = ["Attendance", "MakeupBooking"]
