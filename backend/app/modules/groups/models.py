"""
ORM-модели групп, шаблонов расписания, преподавателей, студентов и связей с родителями.
"""

from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, LessonFormat, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.groups.types import GroupStatus, GroupStudentStatus, GuardianLinkStatus


class Group(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Учебная группа — экземпляр курса в филиале.

    Attributes:
        course_id: UUID курса.
        branch_id: UUID филиала.
        title: Название группы.
        status: Статус группы (draft/recruiting/active/...).
        start_date: Плановая дата старта группы (локальная).
        end_date: Плановая дата окончания группы (локальная).
        capacity: Максимальная вместимость группы.
        rate_coefficient: Коэффициент ставки преподавателя группы.
        plan_version: Версия плана курса группы.
        academic_head_id: UUID завуча группы.
        is_public: Признак показа группы в наборах.
        cancellation_reason: Причина отмены занятия или группы.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Статусы и переходы описаны в §7.1 спецификации; коэффициент ставки
        преподавателя может переопределяться вручную.

    Examples:
        >>> Group.__tablename__
        'groups'
    """

    __tablename__ = "groups"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'draft'"))
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    rate_coefficient: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default=text("1.00"))
    plan_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    academic_head_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    cancellation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint(build_enum_check("status", GroupStatus), name="status_valid"),
        CheckConstraint("capacity > 0", name="capacity_positive"),
        CheckConstraint("rate_coefficient > 0", name="rate_coefficient_positive"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="date_order_valid"),
    )


class GroupScheduleSlot(UUIDPrimaryKeyMixin, Base):
    """
    Шаблон еженедельного расписания группы.

    Attributes:
        group_id: UUID группы.
        weekday: День недели занятия (1 — пн, 7 — вс).
        starts_local_time: Локальное время начала занятия по филиалу.
        duration_minutes: Длительность занятия в минутах.
        format: Формат проведения (offline/online).
        location: Аудитория или место проведения занятия.
        meeting_url: Ссылка на видеоконференцию.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        `weekday` — от 1 (понедельник) до 7 (воскресенье); время локальное
        для часового пояса филиала.

    Examples:
        >>> GroupScheduleSlot.__tablename__
        'group_schedule_slots'
    """

    __tablename__ = "group_schedule_slots"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    weekday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    starts_local_time: Mapped[time] = mapped_column(Time, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    format: Mapped[str] = mapped_column(String(16), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    meeting_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        CheckConstraint("weekday BETWEEN 1 AND 7", name="weekday_valid"),
        CheckConstraint("duration_minutes > 0", name="duration_positive"),
        CheckConstraint(build_enum_check("format", LessonFormat), name="format_valid"),
    )


class GroupTeacher(UUIDPrimaryKeyMixin, Base):
    """
    Назначение преподавателя на группу с признаком основного и датой снятия.

    Attributes:
        group_id: UUID группы.
        teacher_id: UUID преподавателя.
        is_primary: Признак основного преподавателя группы.
        assigned_at: Время назначения преподавателя на группу (UTC).
        unassigned_at: Время снятия преподавателя с группы (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Частичные уникальные индексы не допускают двух активных назначений
        одного преподавателя и двух активных основных преподавателей в группе.

    Examples:
        >>> GroupTeacher.__tablename__
        'group_teachers'
    """

    __tablename__ = "group_teachers"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    teacher_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    unassigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index(
            "uq_group_teachers_primary_active",
            "group_id",
            unique=True,
            postgresql_where=text("is_primary AND unassigned_at IS NULL"),
        ),
        Index(
            "uq_group_teachers_active",
            "group_id",
            "teacher_id",
            unique=True,
            postgresql_where=text("unassigned_at IS NULL"),
        ),
    )


class GroupStudent(UUIDPrimaryKeyMixin, Base):
    """
    Запись студента в группу с историей статусов зачисления.

    Attributes:
        group_id: UUID группы.
        student_id: UUID студента.
        status: Статус записи студента в группу.
        joined_at: Время зачисления студента в группу (UTC).
        left_at: Время выбытия студента из группы (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Частичный уникальный индекс запрещает две активные записи одного
        студента в одной группе; активность в одном филиале контролирует сервис.

    Examples:
        >>> GroupStudent.__tablename__
        'group_students'
    """

    __tablename__ = "group_students"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'active'"))
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    left_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(build_enum_check("status", GroupStudentStatus), name="status_valid"),
        Index(
            "uq_group_students_active_group_student",
            "group_id",
            "student_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )


class GuardianLink(UUIDPrimaryKeyMixin, Base):
    """
    Связь «родитель/куратор — студент» с подтверждением студентом.

    Attributes:
        guardian_id: UUID родителя или куратора.
        student_id: UUID студента.
        relation: Тип родственной связи со студентом.
        status: Статус связи родитель-студент.
        confirmed_at: Время подтверждения связи (UTC).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Статусы проходят `pending -> active -> revoked`; активная пара
        «родитель — студент» уникальна.

    Examples:
        >>> GuardianLink.__tablename__
        'guardian_links'
    """

    __tablename__ = "guardian_links"

    guardian_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relation: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'parent'"))
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'pending'"))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        CheckConstraint("guardian_id <> student_id", name="distinct_users_valid"),
        CheckConstraint(build_enum_check("status", GuardianLinkStatus), name="status_valid"),
        Index(
            "uq_guardian_links_active_pair",
            "guardian_id",
            "student_id",
            unique=True,
            postgresql_where=text("status IN ('pending', 'active')"),
        ),
    )


__all__ = ["Group", "GroupScheduleSlot", "GroupStudent", "GroupTeacher", "GuardianLink"]
