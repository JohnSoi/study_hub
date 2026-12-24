"""
ORM-модели занятий, истории переносов и запросов студентов на перенос.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, LessonFormat, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.schedule.types import LessonChangeRequestStatus, LessonStatus


class Lesson(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Конкретное занятие группы по теме учебного плана.

    Attributes:
        group_id: UUID группы.
        plan_item_id: UUID темы учебного плана.
        teacher_id: UUID преподавателя занятия.
        starts_at: Время начала занятия (UTC).
        ends_at: Время окончания занятия (UTC).
        status: Статус занятия (planned/held/cancelled...).
        format: Формат занятия (offline/online).
        location: Аудитория или место проведения занятия.
        meeting_url: Ссылка на видеоконференцию.
        meeting_link_published_at: Время публикации онлайн-ссылки (UTC).
        cancellation_reason: Причина отмены занятия или группы.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Время хранится в UTC; `meeting_link_published_at` фиксирует публикацию
        онлайн-ссылки. Статус `held` означает проведённое занятие.

    Examples:
        >>> Lesson.__tablename__
        'lessons'
    """

    __tablename__ = "lessons"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_item_id: Mapped[UUID] = mapped_column(
        ForeignKey("course_plan_items.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    teacher_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, server_default=text("'planned'"))
    format: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'offline'"))
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    meeting_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    meeting_link_published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancellation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("ends_at > starts_at", name="time_order_valid"),
        CheckConstraint(build_enum_check("status", LessonStatus), name="status_valid"),
        CheckConstraint(build_enum_check("format", LessonFormat), name="format_valid"),
    )


class LessonReschedule(UUIDPrimaryKeyMixin, Base):
    """
    Запись истории переноса одного занятия.

    Attributes:
        lesson_id: UUID занятия.
        old_starts_at: Старое время начала занятия (UTC).
        old_ends_at: Старое время окончания занятия (UTC).
        new_starts_at: Новое время начала занятия (UTC).
        new_ends_at: Новое время окончания занятия (UTC).
        initiated_by: UUID инициатора переноса занятия.
        initiated_by_role: Роль инициатора переноса занятия.
        reason: Причина действия.
        created_at: Время создания записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Хранит старое и новое время, инициатора, причину и дату переноса;
        используется в журнале и календаре.

    Examples:
        >>> LessonReschedule.__tablename__
        'lesson_reschedules'
    """

    __tablename__ = "lesson_reschedules"

    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    old_starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    old_ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    new_starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    new_ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    initiated_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    initiated_by_role: Mapped[str | None] = mapped_column(String(32), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        CheckConstraint("old_ends_at > old_starts_at", name="old_time_order_valid"),
        CheckConstraint("new_ends_at > new_starts_at", name="new_time_order_valid"),
    )


class LessonChangeRequest(UUIDPrimaryKeyMixin, Base):
    """
    Запрос студента на перенос занятия, решение по которому принимает завуч.

    Attributes:
        lesson_id: UUID занятия.
        student_id: UUID студента.
        requested_starts_at: Желаемое время начала занятия (UTC).
        reason: Причина действия.
        status: Статус запроса на перенос.
        decided_by: UUID пользователя, принявшего решение.
        decided_at: Время решения по запросу на перенос (UTC).
        decision_comment: Комментарий к решению по запросу на перенос.
        created_at: Время создания записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Запрос не меняет занятие до решения завуча; статус фиксирует результат.

    Examples:
        >>> LessonChangeRequest.__tablename__
        'lesson_change_requests'
    """

    __tablename__ = "lesson_change_requests"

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
    requested_starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'pending'"))
    decided_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        CheckConstraint(
            build_enum_check("status", LessonChangeRequestStatus),
            name="status_valid",
        ),
    )


__all__ = ["Lesson", "LessonChangeRequest", "LessonReschedule"]
