"""
ORM-модели отзывов о курсах и оценок преподавателей.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy import text as sql_text
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.feedback.types import ModerationStatus


class Review(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Отзыв о курсе с рейтингом 1–5 и модерацией перед публикацией.

    Attributes:
        course_id: UUID курса.
        author_user_id: UUID автора отзыва (NULL после обезличивания).
        author_name: Отображаемое имя автора отзыва.
        rating: Оценка по шкале 1–5.
        text: Текст отзыва о курсе.
        status: Статус модерации отзыва.
        is_public: Признак публичности сущности.
        moderated_by: UUID модератора.
        moderated_at: Время модерации (UTC).
        moderation_reason: Причина решения модерации.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Флаг `is_public` не может быть выставлен без статуса `approved`;
        автор может быть обезличен (`author_user_id IS NULL`), сохраняя имя.

    Examples:
        >>> Review.__tablename__
        'reviews'
    """

    __tablename__ = "reviews"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    author_name: Mapped[str] = mapped_column(String(200), nullable=False)
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=sql_text("'pending'"))
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sql_text("false"))
    moderated_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    moderated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    moderation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="rating_valid"),
        CheckConstraint(build_enum_check("status", ModerationStatus), name="status_valid"),
        CheckConstraint(
            f"NOT is_public OR status = '{ModerationStatus.APPROVED.value}'",
            name="public_requires_approval",
        ),
    )


class TeacherRating(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Оценка преподавателя студентом с опциональным комментарием и модерацией.

    Attributes:
        teacher_id: UUID преподавателя.
        student_id: UUID студента.
        rating: Оценка по шкале 1–5.
        comment: Текст комментария к оценке.
        comment_status: Статус модерации комментария к оценке.
        comment_is_public: Признак публикации комментария к оценке.
        moderated_by: UUID модератора.
        moderated_at: Время модерации (UTC).
        moderation_reason: Причина решения модерации.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Одна актуальная оценка на пару «студент — преподаватель»; студент
        не может оценивать себя. Комментарий публикуется только после
        одобрения (`comment_status = 'approved'`).

    Examples:
        >>> TeacherRating.__tablename__
        'teacher_ratings'
    """

    __tablename__ = "teacher_ratings"

    teacher_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    comment_status: Mapped[str | None] = mapped_column(String(16), nullable=True)
    comment_is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    moderated_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    moderated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    moderation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("teacher_id", "student_id", name="uq_teacher_ratings_teacher_student"),
        CheckConstraint("teacher_id <> student_id", name="distinct_users_valid"),
        CheckConstraint("rating BETWEEN 1 AND 5", name="rating_valid"),
        CheckConstraint(
            f"comment_status IS NULL OR {build_enum_check('comment_status', ModerationStatus)}",
            name="comment_status_valid",
        ),
        CheckConstraint(
            f"NOT comment_is_public OR comment_status = '{ModerationStatus.APPROVED.value}'",
            name="comment_public_requires_approval",
        ),
    )


__all__ = ["Review", "TeacherRating"]
