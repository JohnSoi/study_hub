"""
Схемы данных модуля schedule: занятия, переносы, запросы студентов и календарь.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core import LessonFormat

from .types import LessonChangeRequestStatus, LessonStatus


class LessonResponse(BaseModel):
    """
    Представление занятия группы.

    Attributes:
        id: UUID занятия.
        group_id: UUID группы.
        plan_item_id: UUID темы учебного плана.
        plan_item_title: Название темы плана.
        plan_item_position: Позиция темы в плане.
        teacher_id: UUID преподавателя занятия.
        starts_at: Время начала занятия (UTC).
        ends_at: Время окончания занятия (UTC).
        status: Статус занятия.
        format: Формат занятия (`offline`/`online`).
        location: Аудитория или место проведения.
        meeting_url: Ссылка на видеоконференцию.
        meeting_link_published_at: Время публикации ссылки (UTC).
        cancellation_reason: Причина отмены занятия.
        is_rescheduled: Признак того, что занятие переносилось.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Ответ объединяет поля `lessons` с названием/позицией темы и признаком
        переноса из истории `lesson_reschedules`.

    Examples:
        >>> LessonResponse(...)
    """

    id: UUID
    group_id: UUID
    plan_item_id: UUID
    plan_item_title: str
    plan_item_position: int
    teacher_id: UUID | None
    starts_at: datetime
    ends_at: datetime
    status: LessonStatus
    format: str
    location: str | None
    meeting_url: str | None
    meeting_link_published_at: datetime | None
    cancellation_reason: str | None
    is_rescheduled: bool
    created_at: datetime
    updated_at: datetime


class LessonGenerateRequest(BaseModel):
    """
    Тело запроса генерации занятий или создания одного нового занятия.

    Attributes:
        plan_item_id: UUID темы плана для создания отдельного занятия.
        starts_at: Время начала отдельного занятия (UTC или с поясом).
        duration_minutes: Длительность отдельного занятия в минутах.
        format: Формат отдельного занятия.
        location: Аудитория или место проведения отдельного занятия.
        meeting_url: Ссылка на видеоконференцию отдельного занятия.

    Notes:
        Без `plan_item_id` и `starts_at` выполняется генерация всего расписания
        по шаблону и плану курса. Для нового занятия после отмены школы
        обязательны оба поля.

    Examples:
        >>> LessonGenerateRequest()
        LessonGenerateRequest(...)
    """

    model_config = ConfigDict(extra="forbid")

    plan_item_id: UUID | None = None
    starts_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, gt=0)
    format: LessonFormat | None = None
    location: str | None = Field(default=None, max_length=255)
    meeting_url: str | None = Field(default=None, max_length=2048)


class LessonUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления занятия.

    Attributes:
        format: Новый формат занятия.
        location: Новая аудитория или место проведения.
        teacher_id: UUID нового преподавателя занятия.

    Notes:
        Время переносится отдельным эндпоинтом `/lessons/{id}/reschedule`,
        онлайн-ссылка публикуется через `/lessons/{id}/meeting-link`.

    Examples:
        >>> LessonUpdateRequest(location="Аудитория 202")
    """

    model_config = ConfigDict(extra="forbid")

    format: LessonFormat | None = None
    location: str | None = Field(default=None, max_length=255)
    teacher_id: UUID | None = None


class LessonRescheduleRequest(BaseModel):
    """
    Тело запроса переноса одного занятия.

    Attributes:
        new_starts_at: Новое время начала занятия (UTC или с часовым поясом).
        reason: Необязательная причина переноса.

    Notes:
        Длительность занятия сохраняется; переносится только выбранное занятие.

    Examples:
        >>> LessonRescheduleRequest(new_starts_at="2027-01-11T18:00:00Z", reason="Болезнь")
    """

    model_config = ConfigDict(extra="forbid")

    new_starts_at: datetime
    reason: str | None = Field(default=None, max_length=1000)


class LessonRescheduleResponse(BaseModel):
    """
    Запись истории переноса занятия.

    Attributes:
        id: UUID записи истории.
        lesson_id: UUID занятия.
        old_starts_at: Старое время начала (UTC).
        old_ends_at: Старое время окончания (UTC).
        new_starts_at: Новое время начала (UTC).
        new_ends_at: Новое время окончания (UTC).
        initiated_by: UUID инициатора переноса.
        initiated_by_role: Роль инициатора переноса.
        reason: Причина переноса.
        created_at: Время создания записи (UTC).

    Notes:
        Используется в журнале переносов `GET /lessons/{id}/reschedules`.

    Examples:
        >>> LessonRescheduleResponse.model_validate(reschedule)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID
    old_starts_at: datetime
    old_ends_at: datetime
    new_starts_at: datetime
    new_ends_at: datetime
    initiated_by: UUID | None
    initiated_by_role: str | None
    reason: str | None
    created_at: datetime


class LessonCancelRequest(BaseModel):
    """
    Тело запроса отмены занятия школой.

    Attributes:
        reason: Причина отмены занятия.

    Notes:
        Отмена не сдвигает темы плана: тема переносится на новое занятие.

    Examples:
        >>> LessonCancelRequest(reason="Праздничный день")
    """

    model_config = ConfigDict(extra="forbid")

    reason: str = Field(min_length=1, max_length=1000)


class LessonMeetingLinkRequest(BaseModel):
    """
    Тело запроса публикации или изменения онлайн-ссылки занятия.

    Attributes:
        meeting_url: URL видеоконференции.

    Notes:
        Ссылка проверяется валидатором URL и фиксируется время публикации.

    Examples:
        >>> LessonMeetingLinkRequest(meeting_url="https://meet.example.com/abc")
    """

    model_config = ConfigDict(extra="forbid")

    meeting_url: str = Field(min_length=1, max_length=2048)


class LessonChangeRequestCreate(BaseModel):
    """
    Тело запроса студента на перенос занятия.

    Attributes:
        requested_starts_at: Желаемое время начала занятия (UTC или с поясом).
        reason: Причина запроса.

    Notes:
        Запрос не меняет занятие до решения завуча.

    Examples:
        >>> LessonChangeRequestCreate(requested_starts_at="2027-01-12T18:00:00Z", reason="Соревнования")
    """

    model_config = ConfigDict(extra="forbid")

    requested_starts_at: datetime | None = None
    reason: str | None = Field(default=None, max_length=1000)


class LessonChangeDecisionRequest(BaseModel):
    """
    Тело решения завуча по запросу студента на перенос.

    Attributes:
        status: Решение (`approved` или `rejected`).
        decision_comment: Необязательный комментарий к решению.

    Notes:
        При `approved` занятие переносится на запрошенное студентом время.

    Examples:
        >>> LessonChangeDecisionRequest(status="approved", decision_comment="Согласовано")
    """

    model_config = ConfigDict(extra="forbid")

    status: LessonChangeRequestStatus
    decision_comment: str | None = Field(default=None, max_length=1000)


class LessonChangeRequestResponse(BaseModel):
    """
    Представление запроса студента на перенос занятия.

    Attributes:
        id: UUID запроса.
        lesson_id: UUID занятия.
        student_id: UUID студента-инициатора.
        requested_starts_at: Желаемое время начала занятия (UTC).
        reason: Причина запроса.
        status: Статус запроса.
        decided_by: UUID пользователя, принявшего решение.
        decided_at: Время принятия решения (UTC).
        decision_comment: Комментарий к решению.
        created_at: Время создания запроса (UTC).

    Notes:
        Ответ возвращается при создании и решении запроса.

    Examples:
        >>> LessonChangeRequestResponse.model_validate(request)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID
    student_id: UUID
    requested_starts_at: datetime | None
    reason: str | None
    status: LessonChangeRequestStatus
    decided_by: UUID | None
    decided_at: datetime | None
    decision_comment: str | None
    created_at: datetime


class CalendarEventResponse(BaseModel):
    """
    Элемент календаря пользователя.

    Attributes:
        id: UUID занятия.
        group_id: UUID группы.
        group_title: Название группы.
        course_id: UUID курса.
        course_title: Название курса.
        plan_item_id: UUID темы плана.
        topic_title: Название темы занятия.
        branch_id: UUID филиала.
        branch_name: Название филиала.
        starts_at: Время начала в запрошенном часовом поясе.
        ends_at: Время окончания в запрошенном часовом поясе.
        timezone: Часовой пояс выдачи.
        format: Формат занятия.
        location: Аудитория или место проведения.
        meeting_url: Ссылка на видеоконференцию.
        status: Статус занятия.
        is_rescheduled: Признак перенесённого занятия.
        cancellation_reason: Причина отмены занятия.

    Notes:
        Выдача ограничена ролью пользователя и его связями с группами.

    Examples:
        >>> CalendarEventResponse(...)
    """

    id: UUID
    group_id: UUID
    group_title: str
    course_id: UUID
    course_title: str
    plan_item_id: UUID
    topic_title: str
    branch_id: UUID
    branch_name: str
    starts_at: datetime
    ends_at: datetime
    timezone: str
    format: str
    location: str | None
    meeting_url: str | None
    status: LessonStatus
    is_rescheduled: bool
    cancellation_reason: str | None


class CalendarFeedTokenResponse(BaseModel):
    """
    Ответ выдачи персонального токена iCal-подписки.

    Attributes:
        token: Открытый токен (показывается один раз).
        feed_url: Полный URL ленты `.ics` с токеном.
        expires_at: Время истечения токена (UTC).
        created_at: Время создания токена (UTC).

    Notes:
        В БД хранится только SHA-256-хэш токена; прежние активные токены
        пользователя отзываются при выдаче нового.

    Examples:
        >>> CalendarFeedTokenResponse(...)
    """

    token: str
    feed_url: str
    expires_at: datetime | None
    created_at: datetime


__all__ = [
    "CalendarEventResponse",
    "CalendarFeedTokenResponse",
    "LessonCancelRequest",
    "LessonChangeDecisionRequest",
    "LessonChangeRequestCreate",
    "LessonChangeRequestResponse",
    "LessonGenerateRequest",
    "LessonMeetingLinkRequest",
    "LessonRescheduleRequest",
    "LessonRescheduleResponse",
    "LessonResponse",
    "LessonUpdateRequest",
]
