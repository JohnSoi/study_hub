"""
Схемы данных модуля groups для межмодульных запросов о ресурсах филиала.
"""

from datetime import date, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from .types import GroupStatus


class ActiveGroupRef(BaseModel):
    """
    Краткая ссылка на активную группу филиала.

    Attributes:
        id: UUID группы.
        title: Название группы.
        status: Статус группы (`recruiting` или `active`).

    Notes:
        Используется при проверке возможности закрытия филиала, без раскрытия
        лишних данных о группе.

    Examples:
        >>> ActiveGroupRef(id=group_id, title="B1 вечерняя", status=GroupStatus.ACTIVE)
    """

    model_config = ConfigDict(frozen=True)

    id: UUID
    title: str
    status: GroupStatus


class ActiveTeacherRef(BaseModel):
    """
    Краткая ссылка на активное назначение преподавателя на группу филиала.

    Attributes:
        id: UUID записи `group_teachers`.
        group_id: UUID группы.
        teacher_id: UUID преподавателя.

    Notes:
        Возвращается при проверке закрытия филиала для деталей `409`.

    Examples:
        >>> ActiveTeacherRef(id=assignment_id, group_id=group_id, teacher_id=teacher_id)
    """

    model_config = ConfigDict(frozen=True)

    id: UUID
    group_id: UUID
    teacher_id: UUID


class PublicScheduleSlotRef(BaseModel):
    """
    Слот шаблона расписания для публичного представления набора.

    Attributes:
        weekday: День недели (1 — понедельник, 7 — воскресенье).
        starts_local_time: Локальное время начала занятия.
        duration_minutes: Длительность занятия в минутах.
        format: Формат занятия (`offline`/`online`).
        location: Аудитория или место проведения.

    Notes:
        Контакты и служебные поля в публичный DTO не входят.

    Examples:
        >>> PublicScheduleSlotRef(weekday=1, starts_local_time=time(18, 0), duration_minutes=60, format="offline")
    """

    model_config = ConfigDict(from_attributes=True)

    weekday: int
    starts_local_time: time
    duration_minutes: int
    format: str
    location: str | None


class PublicRecruitingGroupRef(BaseModel):
    """
    Публичная ссылка на группу в наборе для формирования «Ближайших наборов».

    Attributes:
        id: UUID группы.
        course_id: UUID курса.
        branch_id: UUID филиала.
        title: Название группы.
        start_date: Плановая дата старта (локальная дата филиала).
        capacity: Вместимость группы.
        active_students_count: Количество активных студентов (для расчёта мест).
        slots: Слоты шаблона расписания.

    Notes:
        Точное число записанных в публичный ответ не выводится — только свободные места.

    Examples:
        >>> PublicRecruitingGroupRef(...)
    """

    id: UUID
    course_id: UUID
    branch_id: UUID
    title: str
    start_date: date
    capacity: int
    active_students_count: int
    slots: list[PublicScheduleSlotRef]


class PublicGroupTeacherRef(BaseModel):
    """
    Ссылка на преподавателя публичной группы для проверки публичной активности.

    Attributes:
        teacher_id: UUID преподавателя.
        branch_id: UUID филиала группы.
        group_id: UUID группы.

    Notes:
        Публичный сервис дополнительно фильтрует открытые публичные филиалы.

    Examples:
        >>> PublicGroupTeacherRef(teacher_id=teacher_id, branch_id=branch_id, group_id=group_id)
    """

    teacher_id: UUID
    branch_id: UUID
    group_id: UUID


__all__ = [
    "ActiveGroupRef",
    "ActiveTeacherRef",
    "PublicGroupTeacherRef",
    "PublicRecruitingGroupRef",
    "PublicScheduleSlotRef",
]
