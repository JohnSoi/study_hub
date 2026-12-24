"""
ORM-модели курсов, планов, переводов, профилей преподавателей и тарифов.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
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

from app.core import Base, CreatedVia, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.catalog.types import CourseDelivery, CourseStatus


class Course(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Учебный курс — глобальная программа, не привязанная к филиалу.

    Attributes:
        slug: Уникальный URL-идентификатор курса.
        title: Название курса.
        description: Описание курса.
        owner_id: UUID владельца курса (завуч/админ).
        status: Статус курса (draft/published/archived).
        is_public: Признак показа курса в каталоге.
        delivery: Формат курса (offline/online).
        lesson_duration_minutes: Длительность занятия курса по умолчанию.
        allowed_start_times: Допустимые локальные времена начала занятий.
        meeting_link_lead_minutes: Срок публикации ссылки до старта (мин).
        created_via: Источник создания (web/api/mcp/cli/system).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Уникальность slug обеспечивается функциональным индексом по `lower(slug)`.
        Цены хранятся отдельно в `subscription_plans`.

    Examples:
        >>> Course.__tablename__
        'courses'
    """

    __tablename__ = "courses"

    slug: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'draft'"))
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    delivery: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'offline'"))
    lesson_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("60"))
    allowed_start_times: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    meeting_link_lead_minutes: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("30"))
    created_via: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'web'"))

    __table_args__ = (
        CheckConstraint(build_enum_check("status", CourseStatus), name="status_valid"),
        CheckConstraint(build_enum_check("delivery", CourseDelivery), name="delivery_valid"),
        CheckConstraint("lesson_duration_minutes > 0", name="lesson_duration_positive"),
        CheckConstraint("meeting_link_lead_minutes >= 0", name="meeting_link_lead_non_negative"),
        CheckConstraint(build_enum_check("created_via", CreatedVia), name="created_via_valid"),
        Index("uq_courses_slug_lower", func.lower(slug), unique=True),
    )


class CourseTranslation(UUIDPrimaryKeyMixin, Base):
    """
    Перевод названия и описания курса для конкретной локали.

    Attributes:
        course_id: UUID курса.
        locale: Локаль перевода или пользователя (ru/en).
        title: Название сущности.
        description: Описание сущности.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Пара `(course_id, locale)` уникальна.

    Examples:
        >>> CourseTranslation.__tablename__
        'course_translations'
    """

    __tablename__ = "course_translations"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (UniqueConstraint("course_id", "locale", name="uq_course_translations_course_locale"),)


class CoursePlanItem(UUIDPrimaryKeyMixin, Base):
    """
    Тема учебного плана курса с фиксированной позицией.

    Attributes:
        course_id: UUID курса.
        position: Позиция элемента в упорядоченном списке.
        title: Название сущности.
        description: Описание сущности.
        planned_minutes: Плановая длительность темы в минутах.
        materials: Ссылки на материалы темы (JSON-массив).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Позиция темы уникальна в курсе и определяет строгий порядок прохождения.

    Examples:
        >>> CoursePlanItem.__tablename__
        'course_plan_items'
    """

    __tablename__ = "course_plan_items"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    planned_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    materials: Mapped[list[Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        UniqueConstraint("course_id", "position", name="uq_course_plan_items_course_position"),
        CheckConstraint("position >= 1", name="position_positive"),
        CheckConstraint("planned_minutes IS NULL OR planned_minutes > 0", name="planned_minutes_positive"),
    )


class CoursePlanVersion(UUIDPrimaryKeyMixin, Base):
    """
    Опубликованная версия учебного плана курса со снимком тем.

    Attributes:
        course_id: UUID курса.
        version: Номер версии плана курса.
        snapshot: Снимок тем плана при публикации версии (JSONB).
        published_at: Время публикации (UTC).
        published_by: UUID пользователя, опубликовавшего сущность.
        id: Первичный ключ записи (UUID).

    Notes:
        Позволяет активным группам сохранять план, зафиксированный при старте.

    Examples:
        >>> CoursePlanVersion.__tablename__
        'course_plan_versions'
    """

    __tablename__ = "course_plan_versions"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[list[Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    published_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint("course_id", "version", name="uq_course_plan_versions_course_version"),
        CheckConstraint("version >= 1", name="version_positive"),
    )


class TeacherProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Публичный профиль преподавателя.

    Attributes:
        user_id: UUID пользователя.
        display_name: Отображаемое имя преподавателя.
        bio: Биография преподавателя для публичного профиля.
        photo_key: Ключ хранения фото преподавателя.
        is_public: Признак публичности сущности.
        published_by: UUID пользователя, опубликовавшего сущность.
        published_at: Время публикации (UTC).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Публикацию выставляет только завуч, директор или админ; преподаватель
        может редактировать поля профиля, но не флаг `is_public`.

    Examples:
        >>> TeacherProfile.__tablename__
        'teacher_profiles'
    """

    __tablename__ = "teacher_profiles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    published_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (UniqueConstraint("user_id", name="uq_teacher_profiles_user_id"),)


class SubscriptionPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Тариф курса для филиала: количество занятий и цена в минорных единицах.

    Attributes:
        course_id: UUID курса.
        branch_id: UUID филиала.
        lessons_count: Количество занятий в тарифе.
        price_minor: Цена тарифа в минорных единицах.
        currency: Код валюты ISO 4217.
        is_active: Признак активности записи.
        valid_from: Начало срока действия.
        valid_to: Окончание срока действия (NULL — бессрочно).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Изменения тарифа не затрагивают уже выставленные счета.

    Examples:
        >>> SubscriptionPlan.__tablename__
        'subscription_plans'
    """

    __tablename__ = "subscription_plans"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    lessons_count: Mapped[int] = mapped_column(Integer, nullable=False)
    price_minor: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    valid_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("lessons_count > 0", name="lessons_count_positive"),
        CheckConstraint("price_minor >= 0", name="price_non_negative"),
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to > valid_from",
            name="valid_window_valid",
        ),
    )


__all__ = [
    "Course",
    "CoursePlanItem",
    "CoursePlanVersion",
    "CourseTranslation",
    "SubscriptionPlan",
    "TeacherProfile",
]
