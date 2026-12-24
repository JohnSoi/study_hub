"""
ORM-модели учебного контента: модулей, материалов, заданий, сдач, тестов и попыток.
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
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy import text as sql_text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, CreatedVia, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.learning.types import (
    MaterialType,
    QuestionType,
    QuizAttemptStatus,
    QuizStatus,
    SubmissionStatus,
)


class CourseModule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Необязательная группировка тем курса.

    Attributes:
        course_id: UUID курса.
        title: Название сущности.
        description: Описание сущности.
        position: Позиция элемента в упорядоченном списке.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Позиция модуля определяет порядок отображения в курсе.

    Examples:
        >>> CourseModule.__tablename__
        'course_modules'
    """

    __tablename__ = "course_modules"

    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))

    __table_args__ = (
        UniqueConstraint("course_id", "position", name="uq_course_modules_course_position"),
        CheckConstraint("position >= 1", name="position_positive"),
    )


class Material(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Учебный материал группы: текст, ссылка или файл, привязанный к теме или модулю.

    Attributes:
        group_id: UUID группы.
        module_id: UUID модуля курса.
        plan_item_id: UUID темы учебного плана.
        type: Тип материала (text/link/file).
        title: Название учебного материала.
        content: Содержимое материала (текст или ссылка).
        file_key: Случайный ключ хранения файла.
        original_filename: Исходное имя загруженного файла.
        mime_type: MIME-тип загруженного файла.
        size_bytes: Размер файла в байтах.
        created_by: UUID пользователя, создавшего запись.
        created_via: Источник создания (web/api/mcp/cli/system).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Для файлов хранится случайный ключ хранения, исходное имя, MIME-тип и размер.

    Examples:
        >>> Material.__tablename__
        'materials'
    """

    __tablename__ = "materials"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("course_modules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    plan_item_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("course_plan_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(16), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    original_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_via: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'web'"))

    __table_args__ = (
        CheckConstraint(build_enum_check("type", MaterialType), name="type_valid"),
        CheckConstraint(build_enum_check("created_via", CreatedVia), name="created_via_valid"),
        CheckConstraint("type = 'file' OR content IS NOT NULL", name="content_required"),
        CheckConstraint("type <> 'file' OR file_key IS NOT NULL", name="file_key_required"),
    )


class Assignment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Задание группы со сроком сдачи и максимальным баллом.

    Attributes:
        group_id: UUID группы.
        plan_item_id: UUID темы учебного плана.
        title: Название задания.
        description: Описание сущности.
        due_at: Срок сдачи задания или оплаты счёта (UTC).
        max_score: Максимальный балл за задание.
        allow_late: Разрешает сдачу задания после срока due_at.
        created_by: UUID пользователя, создавшего запись.
        created_via: Источник создания (web/api/mcp/cli/system).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        `allow_late` разрешает сдачу после `due_at`; оценивание ограничено `max_score`.

    Examples:
        >>> Assignment.__tablename__
        'assignments'
    """

    __tablename__ = "assignments"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_item_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("course_plan_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("100"))
    allow_late: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_via: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'web'"))

    __table_args__ = (
        CheckConstraint("max_score > 0", name="max_score_positive"),
        CheckConstraint(build_enum_check("created_via", CreatedVia), name="created_via_valid"),
    )


class Submission(UUIDPrimaryKeyMixin, Base):
    """
    Сдача задания студентом с текстом, файлом, оценкой и обратной связью.

    Attributes:
        assignment_id: UUID задания.
        student_id: UUID студента.
        text_answer: Текстовый ответ студента на задание.
        file_key: Случайный ключ хранения файла.
        original_filename: Исходное имя загруженного файла.
        mime_type: MIME-тип загруженного файла.
        size_bytes: Размер файла в байтах.
        status: Статус сдачи (submitted/graded).
        is_late: Признак сдачи задания после срока.
        score: Выставленный балл за сдачу задания.
        feedback: Обратная связь преподавателя по сдаче задания.
        graded_by: UUID пользователя, оценившего сдачу.
        graded_at: Время оценивания сдачи (UTC).
        submitted_at: Время отправки сдачи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Одна актуальная сдача на пару `(assignment_id, student_id)`; повторная
        сдача до оценивания перезаписывает содержимое.

    Examples:
        >>> Submission.__tablename__
        'submissions'
    """

    __tablename__ = "submissions"

    assignment_id: Mapped[UUID] = mapped_column(
        ForeignKey("assignments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    text_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    original_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'submitted'"))
    is_late: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    graded_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    graded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        UniqueConstraint("assignment_id", "student_id", name="uq_submissions_assignment_student"),
        CheckConstraint(build_enum_check("status", SubmissionStatus), name="status_valid"),
        CheckConstraint("score IS NULL OR score >= 0", name="score_non_negative"),
        CheckConstraint("text_answer IS NOT NULL OR file_key IS NOT NULL", name="content_required"),
    )


class Quiz(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Онлайн-тест группы с лимитом времени, попытками и окном доступности.

    Attributes:
        group_id: UUID группы.
        plan_item_id: UUID темы учебного плана.
        title: Название теста.
        description: Описание сущности.
        time_limit_minutes: Лимит времени на тест в минутах.
        max_attempts: Максимальное число попыток прохождения теста.
        passing_score: Проходной балл теста в процентах.
        shuffle_questions: Признак перемешивания вопросов теста.
        available_from: Начало окна доступности теста (UTC).
        available_until: Конец окна доступности теста (UTC).
        status: Статус сущности.
        created_by: UUID пользователя, создавшего запись.
        created_via: Источник создания (web/api/mcp/cli/system).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Статус `published` открывает тест студентам в пределах окна доступности.

    Examples:
        >>> Quiz.__tablename__
        'quizzes'
    """

    __tablename__ = "quizzes"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_item_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("course_plan_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_limit_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    passing_score: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text("60"))
    shuffle_questions: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    available_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    available_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'draft'"))
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_via: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'web'"))

    __table_args__ = (
        CheckConstraint(build_enum_check("status", QuizStatus), name="status_valid"),
        CheckConstraint("max_attempts > 0", name="max_attempts_positive"),
        CheckConstraint("passing_score BETWEEN 0 AND 100", name="passing_score_range_valid"),
        CheckConstraint("time_limit_minutes IS NULL OR time_limit_minutes > 0", name="time_limit_positive"),
        CheckConstraint(
            "available_until IS NULL OR available_from IS NULL OR available_until > available_from",
            name="available_window_valid",
        ),
        CheckConstraint(build_enum_check("created_via", CreatedVia), name="created_via_valid"),
    )


class QuizQuestion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Вопрос теста с типом, вариантами и правильным ответом.

    Attributes:
        quiz_id: UUID теста.
        type: Тип вопроса теста.
        text: Текст вопроса теста.
        options: Варианты ответов тестового вопроса (JSONB).
        correct_answer: Правильный ответ на вопрос (скрыт от студентов).
        points: Количество баллов за вопрос теста.
        position: Позиция элемента в упорядоченном списке.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        `correct_answer` хранится как JSONB и никогда не отдаётся студентам
        во время прохождения теста.

    Examples:
        >>> QuizQuestion.__tablename__
        'quiz_questions'
    """

    __tablename__ = "quiz_questions"

    quiz_id: Mapped[UUID] = mapped_column(
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(24), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[list[Any] | None] = mapped_column(JSONB, nullable=True)
    correct_answer: Mapped[Any] = mapped_column(JSONB, nullable=False)
    points: Mapped[int] = mapped_column(Integer, nullable=False, server_default=sql_text("1"))
    position: Mapped[int] = mapped_column(Integer, nullable=False, server_default=sql_text("1"))

    __table_args__ = (
        UniqueConstraint("quiz_id", "position", name="uq_quiz_questions_quiz_position"),
        CheckConstraint(build_enum_check("type", QuestionType), name="type_valid"),
        CheckConstraint("points > 0", name="points_positive"),
        CheckConstraint("position >= 1", name="position_positive"),
    )


class QuizAttempt(UUIDPrimaryKeyMixin, Base):
    """
    Попытка прохождения теста студентом с серверным таймером и результатом.

    Attributes:
        quiz_id: UUID теста.
        student_id: UUID студента.
        attempt_number: Номер попытки студента в рамках теста.
        status: Статус попытки теста.
        started_at: Время начала попытки теста (UTC).
        expires_at: Время истечения срока действия (UTC).
        completed_at: Время завершения попытки теста (UTC).
        answers: Ответы студента на вопросы попытки (JSONB).
        score_percent: Результат автопроверки теста в процентах.
        passed: Признак успешного прохождения теста.
        id: Первичный ключ записи (UUID).

    Notes:
        Номер попытки уникален в рамках пары «тест — студент»; ответы хранятся
        в JSONB, итог автопроверки — в `score_percent` и `passed`.

    Examples:
        >>> QuizAttempt.__tablename__
        'quiz_attempts'
    """

    __tablename__ = "quiz_attempts"

    quiz_id: Mapped[UUID] = mapped_column(
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'in_progress'"))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    answers: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    score_percent: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "quiz_id",
            "student_id",
            "attempt_number",
            name="uq_quiz_attempts_quiz_student_attempt",
        ),
        CheckConstraint("attempt_number >= 1", name="attempt_number_positive"),
        CheckConstraint(build_enum_check("status", QuizAttemptStatus), name="status_valid"),
        CheckConstraint("score_percent IS NULL OR score_percent BETWEEN 0 AND 100", name="score_range_valid"),
    )


__all__ = [
    "Assignment",
    "CourseModule",
    "Material",
    "Quiz",
    "QuizAttempt",
    "QuizQuestion",
    "Submission",
]
