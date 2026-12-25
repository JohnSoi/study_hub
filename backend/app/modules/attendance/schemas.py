"""
Схемы данных модуля attendance: отметки посещаемости и отработки.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from .types import AttendanceStatus, MakeupStatus


class AttendanceMarkInput(BaseModel):
    """
    Одна отметка посещаемости в массовом запросе.

    Attributes:
        student_id: UUID студента.
        status: Статус посещаемости.
        comment: Необязательный комментарий преподавателя.

    Notes:
        Студент должен быть активным участником занятия или записан на
        отработку в это занятие.

    Examples:
        >>> AttendanceMarkInput(student_id=student_id, status="present")
    """

    model_config = ConfigDict(extra="forbid")

    student_id: UUID
    status: AttendanceStatus
    comment: str | None = Field(default=None, max_length=1000)


class AttendanceBulkUpsertRequest(BaseModel):
    """
    Тело массовой отметки посещаемости занятия.

    Attributes:
        items: Список отметок студентов.
        reason: Причина исправления отметок за пределами окна редактирования.

    Notes:
        Пара `student_id` должна быть уникальной в пределах запроса. Причина
        обязательна, если преподаватель/завуч исправляет отметку позже
        `ATTENDANCE_EDIT_WINDOW_HOURS`, для завуча, директора и админа.

    Examples:
        >>> AttendanceBulkUpsertRequest(
        ...     items=[AttendanceMarkInput(student_id=student_id, status="present")]
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    items: list[AttendanceMarkInput]
    reason: str | None = Field(default=None, max_length=1000)


class AttendanceResponse(BaseModel):
    """
    Представление отметки посещаемости студента.

    Attributes:
        id: UUID отметки.
        lesson_id: UUID занятия.
        student_id: UUID студента.
        status: Статус посещаемости.
        comment: Комментарий к отметке.
        marked_by: UUID пользователя, выставившего отметку.
        marked_at: Время последнего выставления отметки (UTC).
        charged: Признак списания занятия с абонемента.

    Notes:
        Флаг `charged` заполняется интеграцией с абонементами (этап 9);
        отметки отработок (`makeup_attended`) не списывают абонемент.

    Examples:
        >>> AttendanceResponse.model_validate(attendance)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID
    student_id: UUID
    status: AttendanceStatus
    comment: str | None
    marked_by: UUID | None
    marked_at: datetime
    charged: bool


class AttendanceCorrectRequest(BaseModel):
    """
    Тело исправления отдельной отметки посещаемости.

    Attributes:
        status: Новый статус посещаемости.
        comment: Новый комментарий (может быть `null`).
        reason: Причина исправления (обязательна после окна редактирования
            для завуча, директора и администратора).

    Notes:
        Используется эндпоинтом `POST /attendance/{id}/correct`.

    Examples:
        >>> AttendanceCorrectRequest(status="excused", reason="Справка")
    """

    model_config = ConfigDict(extra="forbid")

    status: AttendanceStatus
    comment: str | None = Field(default=None, max_length=1000)
    reason: str | None = Field(default=None, max_length=1000)


class MakeupAvailableSlotResponse(BaseModel):
    """
    Свободный слот занятия, доступный для отработки пропуска.

    Attributes:
        id: UUID целевого занятия.
        group_id: UUID группы занятия.
        group_title: Название группы.
        course_id: UUID курса.
        course_title: Название курса.
        plan_item_id: UUID темы плана.
        topic_title: Название темы занятия.
        branch_id: UUID филиала.
        branch_name: Название филиала.
        starts_at: Время начала занятия (UTC).
        ends_at: Время окончания занятия (UTC).
        format: Формат занятия.
        location: Аудитория или место проведения.
        meeting_url: Ссылка на видеоконференцию.
        free_places: Количество свободных мест с учётом активных студентов и отработок.

    Notes:
        Возвращаются только занятия той же темы, в будущем, в открытом
        доступном филиале, без пересечений с занятиями и отработками студента.

    Examples:
        >>> MakeupAvailableSlotResponse(...)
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
    format: str
    location: str | None
    meeting_url: str | None
    free_places: int


class MakeupCreateRequest(BaseModel):
    """
    Тело запроса записи на отработку пропущенного занятия.

    Attributes:
        attendance_id: UUID отметки пропущенного занятия (`absent` или `excused`).
        target_lesson_id: UUID выбранного будущего занятия той же темы.

    Notes:
        Создавать запись может сам студент, родитель подопечного или завуч
        группы пропущенного занятия; одна отметка допускает одну отработку.

    Examples:
        >>> MakeupCreateRequest(attendance_id=missed_attendance_id, target_lesson_id=target_lesson_id)
    """

    model_config = ConfigDict(extra="forbid")

    attendance_id: UUID
    target_lesson_id: UUID


class MakeupResponse(BaseModel):
    """
    Представление записи студента на отработку.

    Attributes:
        id: UUID записи на отработку.
        missed_attendance_id: UUID отметки пропущенного занятия.
        missed_lesson_id: UUID пропущенного занятия.
        missed_group_id: UUID группы пропущенного занятия.
        missed_group_title: Название группы пропущенного занятия.
        missed_topic_title: Название темы пропущенного занятия.
        target_lesson_id: UUID целевого занятия отработки.
        target_group_id: UUID группы целевого занятия.
        target_group_title: Название группы целевого занятия.
        target_topic_title: Название темы отработки.
        target_starts_at: Время начала целевого занятия (UTC).
        target_ends_at: Время окончания целевого занятия (UTC).
        student_id: UUID студента.
        status: Статус записи на отработку.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        cancelled_at: Время отмены записи (UTC).

    Notes:
        Используется очередью завуча и личным кабинетом студента/родителя.

    Examples:
        >>> MakeupResponse(...)
    """

    id: UUID
    missed_attendance_id: UUID
    missed_lesson_id: UUID
    missed_group_id: UUID
    missed_group_title: str
    missed_topic_title: str
    target_lesson_id: UUID
    target_group_id: UUID
    target_group_title: str
    target_topic_title: str
    target_starts_at: datetime
    target_ends_at: datetime
    student_id: UUID
    status: MakeupStatus
    created_at: datetime
    updated_at: datetime
    cancelled_at: datetime | None


__all__ = [
    "AttendanceBulkUpsertRequest",
    "AttendanceCorrectRequest",
    "AttendanceMarkInput",
    "AttendanceResponse",
    "MakeupAvailableSlotResponse",
    "MakeupCreateRequest",
    "MakeupResponse",
]
