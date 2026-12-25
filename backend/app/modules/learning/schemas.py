"""
Схемы данных модуля learning: материалы, задания, сдачи, тесты и попытки.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .types import MaterialType, QuestionType, QuizAttemptStatus, QuizStatus, SubmissionStatus


class CourseModuleCreateRequest(BaseModel):
    """
    Тело запроса создания модуля курса.

    Attributes:
        title: Название модуля (1–200 символов).
        description: Необязательное описание модуля.
        position: Необязательная позиция модуля в курсе.

    Notes:
        При отсутствии позиции модуль добавляется в конец списка.

    Examples:
        >>> CourseModuleCreateRequest(title="Модуль 1")
    """

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    position: int | None = Field(default=None, ge=1)


class CourseModuleResponse(BaseModel):
    """
    Представление модуля курса.

    Attributes:
        id: UUID модуля.
        course_id: UUID курса.
        title: Название модуля.
        description: Описание модуля.
        position: Позиция модуля в курсе.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Модуль необязателен для материалов и заданий; служит группировкой.

    Examples:
        >>> CourseModuleResponse.model_validate(module)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    course_id: UUID
    title: str
    description: str | None
    position: int
    created_at: datetime
    updated_at: datetime


class MaterialCreateRequest(BaseModel):
    """
    Тело запроса создания текстового или ссылочного материала.

    Attributes:
        type: Тип материала (`text` или `link`); `file` создаётся загрузкой.
        title: Название материала (1–200 символов).
        content: Текст материала или URL для типа `link`.
        module_id: Необязательный UUID модуля курса.
        plan_item_id: Необязательный UUID темы учебного плана.

    Notes:
        Модуль и тема плана должны относиться к курсу группы материала.

    Examples:
        >>> MaterialCreateRequest(type="link", title="Конспект", content="https://example.com/notes")
    """

    model_config = ConfigDict(extra="forbid")

    type: MaterialType = MaterialType.TEXT
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    module_id: UUID | None = None
    plan_item_id: UUID | None = None


class MaterialResponse(BaseModel):
    """
    Представление учебного материала группы.

    Attributes:
        id: UUID материала.
        group_id: UUID группы.
        module_id: UUID модуля курса или `null`.
        plan_item_id: UUID темы учебного плана или `null`.
        type: Тип материала (`text`/`link`/`file`).
        title: Название материала.
        content: Текст или ссылка (для `file` — `null`).
        original_filename: Исходное имя файла для типа `file`.
        mime_type: MIME-тип файла для типа `file`.
        size_bytes: Размер файла в байтах для типа `file`.
        created_by: UUID автора материала.
        created_via: Источник создания записи.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Ключ хранения файла `file_key` наружу не отдаётся; скачивание идёт
        через авторизованный эндпоинт `/materials/{id}/download`.

    Examples:
        >>> MaterialResponse.model_validate(material)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    module_id: UUID | None
    plan_item_id: UUID | None
    type: MaterialType
    title: str
    content: str | None
    original_filename: str | None
    mime_type: str | None
    size_bytes: int | None
    created_by: UUID | None
    created_via: str
    created_at: datetime
    updated_at: datetime


class AssignmentCreateRequest(BaseModel):
    """
    Тело запроса создания задания группы.

    Attributes:
        title: Название задания (1–200 символов).
        description: Необязательное описание задания.
        plan_item_id: Необязательный UUID темы учебного плана курса группы.
        due_at: Срок сдачи задания (UTC или с часовым поясом).
        max_score: Максимальный балл (положительный, по умолчанию 100).
        allow_late: Разрешает ли сдачу после `due_at`.

    Notes:
        Тема плана должна принадлежать курсу группы.

    Examples:
        >>> AssignmentCreateRequest(title="Эссе", due_at="2027-02-01T18:00:00Z", max_score=10)
    """

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    plan_item_id: UUID | None = None
    due_at: datetime
    max_score: int = Field(default=100, gt=0)
    allow_late: bool = False


class AssignmentResponse(BaseModel):
    """
    Представление задания группы.

    Attributes:
        id: UUID задания.
        group_id: UUID группы.
        plan_item_id: UUID темы плана или `null`.
        title: Название задания.
        description: Описание задания.
        due_at: Срок сдачи задания (UTC).
        max_score: Максимальный балл.
        allow_late: Разрешена ли сдача после срока.
        created_by: UUID автора задания.
        created_via: Источник создания записи.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Сдача и оценка выполняются отдельными эндпоинтами.

    Examples:
        >>> AssignmentResponse.model_validate(assignment)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    plan_item_id: UUID | None
    title: str
    description: str | None
    due_at: datetime
    max_score: int
    allow_late: bool
    created_by: UUID | None
    created_via: str
    created_at: datetime
    updated_at: datetime


class SubmissionGradeRequest(BaseModel):
    """
    Тело запроса оценивания сдачи задания.

    Attributes:
        score: Балл в диапазоне `0..max_score` задания.
        feedback: Необязательная обратная связь преподавателя.

    Notes:
        Границы балла проверяются сервисом по `assignment.max_score`.

    Examples:
        >>> SubmissionGradeRequest(score=8, feedback="Хорошая работа")
    """

    model_config = ConfigDict(extra="forbid")

    score: int = Field(ge=0)
    feedback: str | None = Field(default=None, max_length=4000)


class SubmissionResponse(BaseModel):
    """
    Представление сдачи задания студентом.

    Attributes:
        id: UUID сдачи.
        assignment_id: UUID задания.
        student_id: UUID студента.
        text_answer: Текстовый ответ студента.
        original_filename: Исходное имя файла сдачи.
        mime_type: MIME-тип файла сдачи.
        size_bytes: Размер файла сдачи в байтах.
        status: Статус сдачи (`submitted`/`graded`).
        is_late: Признак сдачи после срока.
        score: Выставленный балл или `null`.
        feedback: Обратная связь преподавателя.
        graded_by: UUID оценившего пользователя.
        graded_at: Время оценивания (UTC).
        submitted_at: Время отправки сдачи (UTC).
        updated_at: Время последнего изменения (UTC).

    Notes:
        Ключ хранения файла `file_key` наружу не отдаётся.

    Examples:
        >>> SubmissionResponse.model_validate(submission)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    assignment_id: UUID
    student_id: UUID
    text_answer: str | None
    original_filename: str | None
    mime_type: str | None
    size_bytes: int | None
    status: SubmissionStatus
    is_late: bool
    score: int | None
    feedback: str | None
    graded_by: UUID | None
    graded_at: datetime | None
    submitted_at: datetime
    updated_at: datetime


class QuizQuestionInput(BaseModel):
    """
    Входные данные вопроса теста.

    Attributes:
        type: Тип вопроса (`single_choice`, `multiple_choice`, `short_text`).
        text: Текст вопроса.
        options: Варианты ответа для тестовых вопросов.
        correct_answer: Правильный ответ (строка или список строк для `multiple_choice`).
        points: Количество баллов за вопрос (по умолчанию 1).

    Notes:
        Согласованность типа, вариантов и ответа проверяется сервисом.

    Examples:
        >>> QuizQuestionInput(
        ...     type="single_choice",
        ...     text="Столица Франции?",
        ...     options=["Париж", "Лондон"],
        ...     correct_answer="Париж",
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    type: QuestionType
    text: str = Field(min_length=1)
    options: list[str] | None = None
    correct_answer: Any
    points: int = Field(default=1, gt=0)


class QuizQuestionResponse(BaseModel):
    """
    Представление вопроса теста для сотрудника (с правильным ответом).

    Attributes:
        id: UUID вопроса.
        quiz_id: UUID теста.
        type: Тип вопроса.
        text: Текст вопроса.
        options: Варианты ответа или `null`.
        correct_answer: Правильный ответ.
        points: Количество баллов за вопрос.
        position: Позиция вопроса в тесте.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Содержит `correct_answer`; никогда не отдаётся студентам.

    Examples:
        >>> QuizQuestionResponse.model_validate(question)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    quiz_id: UUID
    type: QuestionType
    text: str
    options: list[str] | None
    correct_answer: Any
    points: int
    position: int
    created_at: datetime
    updated_at: datetime


class QuizStudentQuestionResponse(BaseModel):
    """
    Представление вопроса теста для студента без правильного ответа.

    Attributes:
        id: UUID вопроса.
        type: Тип вопроса.
        text: Текст вопроса.
        options: Варианты ответа или `null`.
        points: Количество баллов за вопрос.
        position: Позиция вопроса в тесте.

    Notes:
        Поле `correct_answer` намеренно отсутствует.

    Examples:
        >>> QuizStudentQuestionResponse(id=question.id, type="short_text", text="...", points=1, position=1)
    """

    id: UUID
    type: QuestionType
    text: str
    options: list[str] | None
    points: int
    position: int


class QuizCreateRequest(BaseModel):
    """
    Тело запроса создания теста группы.

    Attributes:
        title: Название теста (1–200 символов).
        description: Необязательное описание теста.
        plan_item_id: Необязательный UUID темы плана курса группы.
        time_limit_minutes: Необязательный лимит времени в минутах.
        max_attempts: Максимальное число попыток (по умолчанию 1).
        passing_score: Проходной балл в процентах (0–100).
        shuffle_questions: Перемешивать ли вопросы попытки.
        available_from: Необязательное начало окна доступности.
        available_until: Необязательный конец окна доступности.
        status: Начальный статус теста (`draft` по умолчанию).

    Notes:
        Тест публикуется после добавления хотя бы одного вопроса.

    Examples:
        >>> QuizCreateRequest(title="Тест по теме 1", max_attempts=2, passing_score=70)
    """

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    plan_item_id: UUID | None = None
    time_limit_minutes: int | None = Field(default=None, gt=0)
    max_attempts: int = Field(default=1, gt=0)
    passing_score: int = Field(default=60, ge=0, le=100)
    shuffle_questions: bool = False
    available_from: datetime | None = None
    available_until: datetime | None = None
    status: QuizStatus = QuizStatus.DRAFT

    @model_validator(mode="after")
    def validate_available_window(self) -> "QuizCreateRequest":
        """
        Проверяет порядок границ окна доступности теста.

        Returns:
            QuizCreateRequest: Проверенная модель запроса.

        Raises:
            ValueError: Если `available_until` не позже `available_from`.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> QuizCreateRequest(title="Тест", available_from=start, available_until=end)
        """

        if (
            self.available_from is not None
            and self.available_until is not None
            and self.available_until <= self.available_from
        ):
            raise ValueError("Конец окна доступности должен быть позже начала.")

        return self


class QuizUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления теста.

    Attributes:
        title: Новое название теста.
        description: Новое описание теста.
        plan_item_id: Новая тема плана (или `null`).
        time_limit_minutes: Новый лимит времени.
        max_attempts: Новое число попыток.
        passing_score: Новый проходной балл (0–100).
        shuffle_questions: Новый признак перемешивания вопросов.
        available_from: Новое начало окна доступности.
        available_until: Новый конец окна доступности.
        status: Новый статус теста (`draft`/`published`/`archived`).

    Notes:
        Публикация требует наличия хотя бы одного вопроса.

    Examples:
        >>> QuizUpdateRequest(status="published")
    """

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    plan_item_id: UUID | None = None
    time_limit_minutes: int | None = Field(default=None, gt=0)
    max_attempts: int | None = Field(default=None, gt=0)
    passing_score: int | None = Field(default=None, ge=0, le=100)
    shuffle_questions: bool | None = None
    available_from: datetime | None = None
    available_until: datetime | None = None
    status: QuizStatus | None = None


class QuizResponse(BaseModel):
    """
    Представление теста группы без вопросов.

    Attributes:
        id: UUID теста.
        group_id: UUID группы.
        plan_item_id: UUID темы плана или `null`.
        title: Название теста.
        description: Описание теста.
        time_limit_minutes: Лимит времени в минутах или `null`.
        max_attempts: Максимальное число попыток.
        passing_score: Проходной балл в процентах.
        shuffle_questions: Признак перемешивания вопросов.
        available_from: Начало окна доступности (UTC).
        available_until: Конец окна доступности (UTC).
        status: Статус теста.
        created_by: UUID автора теста.
        created_via: Источник создания записи.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Правильные ответы и вопросы в этот DTO не входят.

    Examples:
        >>> QuizResponse.model_validate(quiz)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    plan_item_id: UUID | None
    title: str
    description: str | None
    time_limit_minutes: int | None
    max_attempts: int
    passing_score: int
    shuffle_questions: bool
    available_from: datetime | None
    available_until: datetime | None
    status: QuizStatus
    created_by: UUID | None
    created_via: str
    created_at: datetime
    updated_at: datetime


class QuizDetailResponse(QuizResponse):
    """
    Детальное представление теста с вопросами и правильными ответами.

    Attributes:
        questions: Вопросы теста с правильными ответами.

    Notes:
        Доступно только сотрудникам с правом управления тестом.

    Examples:
        >>> QuizDetailResponse(**QuizResponse.model_validate(quiz).model_dump(), questions=[])
    """

    questions: list[QuizQuestionResponse]


class QuizAttemptStartResponse(BaseModel):
    """
    Представление начатой попытки теста с вопросами без правильных ответов.

    Attributes:
        id: UUID попытки.
        quiz_id: UUID теста.
        student_id: UUID студента.
        attempt_number: Номер попытки.
        status: Статус попытки (`in_progress`/`completed`/`expired`).
        started_at: Время начала попытки (UTC).
        expires_at: Время истечения попытки (UTC).
        completed_at: Время завершения попытки (UTC).
        answers: Сохранённые ответы студента (JSON-объект).
        score_percent: Результат в процентах или `null`.
        passed: Признак прохождения теста или `null`.
        questions: Вопросы теста без правильных ответов.

    Notes:
        Если у студента уже есть активная неистёкшая попытка, возвращается она.

    Examples:
        >>> QuizAttemptStartResponse(...)
    """

    id: UUID
    quiz_id: UUID
    student_id: UUID
    attempt_number: int
    status: QuizAttemptStatus
    started_at: datetime
    expires_at: datetime
    completed_at: datetime | None
    answers: dict[str, Any]
    score_percent: int | None
    passed: bool | None
    questions: list[QuizStudentQuestionResponse]


class QuizAttemptSubmitRequest(BaseModel):
    """
    Тело запроса отправки ответов попытки теста.

    Attributes:
        answers: Ответы студента, где ключ — строковый UUID вопроса.

    Notes:
        Проверка ответов выполняется автоматически на сервере; правильные
        ответы студенту не раскрываются.

    Examples:
        >>> QuizAttemptSubmitRequest(answers={"<question_id>": "Париж"})
    """

    model_config = ConfigDict(extra="forbid")

    answers: dict[str, Any] = Field(default_factory=dict)


class QuizAttemptResultResponse(BaseModel):
    """
    Представление завершённой попытки теста с результатом.

    Attributes:
        id: UUID попытки.
        quiz_id: UUID теста.
        student_id: UUID студента.
        attempt_number: Номер попытки.
        status: Статус попытки.
        started_at: Время начала попытки (UTC).
        expires_at: Время истечения попытки (UTC).
        completed_at: Время завершения попытки (UTC).
        answers: Ответы студента.
        score_percent: Результат в процентах.
        passed: Признак прохождения теста.

    Notes:
        Правильные ответы в ответе отсутствуют.

    Examples:
        >>> QuizAttemptResultResponse.model_validate(attempt)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    quiz_id: UUID
    student_id: UUID
    attempt_number: int
    status: QuizAttemptStatus
    started_at: datetime
    expires_at: datetime
    completed_at: datetime | None
    answers: dict[str, Any]
    score_percent: int | None
    passed: bool | None


__all__ = [
    "AssignmentCreateRequest",
    "AssignmentResponse",
    "CourseModuleCreateRequest",
    "CourseModuleResponse",
    "MaterialCreateRequest",
    "MaterialResponse",
    "QuizAttemptResultResponse",
    "QuizAttemptStartResponse",
    "QuizAttemptSubmitRequest",
    "QuizCreateRequest",
    "QuizDetailResponse",
    "QuizQuestionInput",
    "QuizQuestionResponse",
    "QuizResponse",
    "QuizStudentQuestionResponse",
    "QuizUpdateRequest",
    "SubmissionGradeRequest",
    "SubmissionResponse",
]
