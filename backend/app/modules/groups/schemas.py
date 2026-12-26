"""
Схемы данных модуля groups: группы, расписание, преподаватели, зачисление и переводы.
"""

from datetime import date, datetime, time
from decimal import Decimal
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.core import LessonFormat

from .consts import LOCAL_TIME_PATTERN
from .types import GroupStatus, GroupStudentStatus, GuardianLinkStatus


class GroupCreateRequest(BaseModel):
    """
    Тело запроса создания группы.

    Attributes:
        course_id: UUID курса.
        branch_id: UUID филиала.
        title: Название группы.
        start_date: Плановая дата старта (локальная дата филиала).
        end_date: Необязательная плановая дата окончания.
        capacity: Вместимость группы.
        rate_coefficient: Коэффициент ставки преподавателя (по умолчанию 1.00).
        academic_head_id: UUID завуча группы.
        is_public: Признак публичности набора.

    Notes:
        Группа создаётся в статусе `draft`; для онлайн-курса требуется онлайн-филиал.

    Examples:
        >>> GroupCreateRequest(
        ...     course_id=course_id,
        ...     branch_id=branch_id,
        ...     title="B1 вечерняя",
        ...     start_date="2027-01-10",
        ...     capacity=12,
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    course_id: UUID
    branch_id: UUID
    title: str = Field(min_length=1, max_length=200)
    start_date: date
    end_date: date | None = None
    capacity: int = Field(gt=0)
    rate_coefficient: Decimal = Field(default=Decimal("1.00"), gt=0)
    academic_head_id: UUID | None = None
    is_public: bool = False

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        """
        Проверяет порядок дат начала и окончания группы.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если `end_date` раньше `start_date`.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> GroupCreateRequest.validate_dates()
        """

        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("Дата окончания не может быть раньше даты начала.")

        return self


class GroupUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления группы.

    Attributes:
        title: Новое название группы.
        start_date: Новая дата старта.
        end_date: Новая дата окончания (можно передать `null`).
        capacity: Новая вместимость.
        is_public: Новый признак публичности набора.

    Notes:
        Статус, преподаватели, завуч, расписание и коэффициент меняются отдельными эндпоинтами.

    Examples:
        >>> GroupUpdateRequest(capacity=15)
    """

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    start_date: date | None = None
    end_date: date | None = None
    capacity: int | None = Field(default=None, gt=0)
    is_public: bool | None = None


class GroupStatusChangeRequest(BaseModel):
    """
    Тело запроса смены статуса группы.

    Attributes:
        status: Целевой статус группы.
        reason: Необязательная причина отмены группы.

    Notes:
        Допустимые переходы проверяются по матрице статусов §7.1.

    Examples:
        >>> GroupStatusChangeRequest(status="recruiting")
    """

    model_config = ConfigDict(extra="forbid")

    status: GroupStatus
    reason: str | None = Field(default=None, max_length=1000)


class GroupScheduleSlotInput(BaseModel):
    """
    Входные данные слота шаблона расписания группы.

    Attributes:
        weekday: День недели (1–7).
        starts_local_time: Время начала в формате HH:MM.
        duration_minutes: Длительность занятия (по умолчанию из курса).
        format: Формат занятия (`offline`/`online`).
        location: Аудитория или место проведения.
        meeting_url: Ссылка на видеоконференцию.

    Notes:
        Время должно входить в `courses.allowed_start_times`, если список не пуст.

    Examples:
        >>> GroupScheduleSlotInput(weekday=1, starts_local_time="18:00", format="offline")
    """

    model_config = ConfigDict(extra="forbid")

    weekday: int = Field(ge=1, le=7)
    starts_local_time: str
    duration_minutes: int | None = Field(default=None, gt=0)
    format: LessonFormat = LessonFormat.OFFLINE
    location: str | None = Field(default=None, max_length=255)
    meeting_url: str | None = Field(default=None, max_length=2048)

    @model_validator(mode="after")
    def validate_start_time_format(self) -> Self:
        """
        Проверяет формат времени начала занятия.

        Returns:
            Self: Проверенная модель слота.

        Raises:
            ValueError: Если время не в формате HH:MM.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> GroupScheduleSlotInput.validate_start_time_format()
        """

        if LOCAL_TIME_PATTERN.fullmatch(self.starts_local_time.strip()) is None:
            raise ValueError("Время должно быть в формате HH:MM.")

        return self


class GroupScheduleSlotsReplaceRequest(BaseModel):
    """
    Тело запроса замены шаблона расписания группы.

    Attributes:
        slots: Новый список слотов расписания.

    Notes:
        Старые слоты заменяются переданным списком атомарно.

    Examples:
        >>> GroupScheduleSlotsReplaceRequest(slots=[...])
    """

    model_config = ConfigDict(extra="forbid")

    slots: list[GroupScheduleSlotInput]


class GroupScheduleSlotResponse(BaseModel):
    """
    Представление слота шаблона расписания группы.

    Attributes:
        id: UUID слота.
        group_id: UUID группы.
        weekday: День недели (1–7).
        starts_local_time: Время начала в формате HH:MM.
        duration_minutes: Длительность занятия в минутах.
        format: Формат занятия.
        location: Аудитория или место проведения.
        meeting_url: Ссылка на видеоконференцию.

    Notes:
        Входит в детальное представление группы.

    Examples:
        >>> GroupScheduleSlotResponse(...)
    """

    id: UUID
    group_id: UUID
    weekday: int
    starts_local_time: str
    duration_minutes: int
    format: str
    location: str | None
    meeting_url: str | None


class GroupTeacherAssignRequest(BaseModel):
    """
    Тело запроса назначения преподавателя на группу.

    Attributes:
        teacher_id: UUID преподавателя.
        is_primary: Признак основного преподавателя.

    Notes:
        Преподаватель должен иметь доступ к филиалу группы (`view` или `manage`).

    Examples:
        >>> GroupTeacherAssignRequest(teacher_id=teacher_id, is_primary=True)
    """

    model_config = ConfigDict(extra="forbid")

    teacher_id: UUID
    is_primary: bool = False


class GroupTeacherResponse(BaseModel):
    """
    Представление назначения преподавателя на группу.

    Attributes:
        id: UUID записи `group_teachers`.
        group_id: UUID группы.
        teacher_id: UUID преподавателя.
        is_primary: Признак основного преподавателя.
        assigned_at: Время назначения (UTC).
        unassigned_at: Время снятия с группы (UTC).

    Notes:
        Активные назначения имеют `unassigned_at = null`.

    Examples:
        >>> GroupTeacherResponse.model_validate(assignment)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    teacher_id: UUID
    is_primary: bool
    assigned_at: datetime
    unassigned_at: datetime | None


class AcademicHeadUpdateRequest(BaseModel):
    """
    Тело запроса назначения завуча группы.

    Attributes:
        academic_head_id: UUID завуча или `null` для снятия.

    Notes:
        Назначать и снимать завуча может только директор или администратор.

    Examples:
        >>> AcademicHeadUpdateRequest(academic_head_id=user_id)
    """

    model_config = ConfigDict(extra="forbid")

    academic_head_id: UUID | None


class RateCoefficientUpdateRequest(BaseModel):
    """
    Тело запроса изменения коэффициента ставки преподавателя группы.

    Attributes:
        rate_coefficient: Новый коэффициент больше нуля (например, 0.70).

    Notes:
        Изменение влияет только на ещё не начисленные занятия.

    Examples:
        >>> RateCoefficientUpdateRequest(rate_coefficient="0.70")
    """

    model_config = ConfigDict(extra="forbid")

    rate_coefficient: Decimal = Field(gt=0)


class GroupResponse(BaseModel):
    """
    Представление группы с активными преподавателями и шаблоном расписания.

    Attributes:
        id: UUID группы.
        course_id: UUID курса.
        branch_id: UUID филиала.
        title: Название группы.
        status: Статус группы.
        start_date: Дата старта группы.
        end_date: Дата окончания группы.
        capacity: Вместимость.
        rate_coefficient: Коэффициент ставки преподавателя.
        plan_version: Зафиксированная версия плана курса.
        academic_head_id: UUID завуча группы.
        is_public: Признак публичности набора.
        cancellation_reason: Причина отмены группы.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).
        schedule_slots: Шаблон расписания группы.
        teachers: Активные преподаватели группы.

    Notes:
        Возвращается эндпоинтами групп и операций управления группой.

    Examples:
        >>> GroupResponse(...)
    """

    id: UUID
    course_id: UUID
    branch_id: UUID
    title: str
    status: GroupStatus
    start_date: date
    end_date: date | None
    capacity: int
    rate_coefficient: Decimal
    plan_version: int | None
    academic_head_id: UUID | None
    is_public: bool
    cancellation_reason: str | None
    created_at: datetime
    updated_at: datetime
    schedule_slots: list[GroupScheduleSlotResponse]
    teachers: list[GroupTeacherResponse]


class GroupEnrollRequest(BaseModel):
    """
    Тело запроса зачисления студента в группу.

    Attributes:
        student_id: UUID студента.

    Notes:
        Студент не может быть активен в двух филиалах одновременно.

    Examples:
        >>> GroupEnrollRequest(student_id=student_id)
    """

    model_config = ConfigDict(extra="forbid")

    student_id: UUID


class GroupStudentResponse(BaseModel):
    """
    Представление записи студента в группе.

    Attributes:
        id: UUID записи `group_students`.
        group_id: UUID группы.
        student_id: UUID студента.
        status: Статус записи (`active`/`transferred`/`completed`/`dropped`).
        joined_at: Время зачисления (UTC).
        left_at: Время выбытия/перевода (UTC).

    Notes:
        История записей сохраняется при переводе и исключении.

    Examples:
        >>> GroupStudentResponse.model_validate(enrollment)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    student_id: UUID
    status: GroupStudentStatus
    joined_at: datetime
    left_at: datetime | None


class GroupTransferRequest(BaseModel):
    """
    Тело запроса перевода студента в другую группу/филиал.

    Attributes:
        target_group_id: UUID целевой группы того же курса.

    Notes:
        Перевод выполняется в одной транзакции: текущая запись становится
        `transferred`, создаётся активная запись в целевой группе.

    Examples:
        >>> GroupTransferRequest(target_group_id=other_group_id)
    """

    model_config = ConfigDict(extra="forbid")

    target_group_id: UUID


class ActiveGroupRef(BaseModel):
    """
    Краткая ссылка на активную группу филиала.

    Attributes:
        id: UUID группы.
        title: Название группы.
        status: Статус группы (`recruiting` или `active`).

    Notes:
        Используется при проверке возможности закрытия филиала.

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
        start_date: Плановая дата старта.
        capacity: Вместимость группы.
        active_students_count: Количество активных студентов.
        slots: Слоты шаблона расписания.

    Notes:
        Точное число записанных в публичный ответ не выводится.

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


class GuardianLinkCreateRequest(BaseModel):
    """
    Тело запроса создания связи «родитель/куратор — студент».

    Attributes:
        student_email: Email студента, с которым устанавливается связь.
        relation: Тип родственной связи (по умолчанию `parent`).

    Notes:
        Создаёт связь в статусе `pending`; подтверждает её студент.

    Examples:
        >>> GuardianLinkCreateRequest(student_email="student@example.com", relation="parent")
    """

    model_config = ConfigDict(extra="forbid")

    student_email: EmailStr
    relation: str = Field(default="parent", min_length=1, max_length=32)


class GuardianLinkResponse(BaseModel):
    """
    Представление связи «родитель/куратор — студент».

    Attributes:
        id: UUID связи.
        guardian_id: UUID родителя или куратора.
        guardian_full_name: Полное имя родителя или куратора.
        student_id: UUID студента.
        student_full_name: Полное имя студента.
        relation: Тип родственной связи.
        status: Статус связи (`pending`/`active`/`revoked`).
        confirmed_at: Время подтверждения связи студентом (UTC) или `null`.
        created_at: Время создания связи (UTC).

    Notes:
        Персональные данные ограничены ФИО участников; пары «родитель — студент»
        уникальны среди активных и ожидающих подтверждения связей.

    Examples:
        >>> GuardianLinkResponse(...)
    """

    id: UUID
    guardian_id: UUID
    guardian_full_name: str
    student_id: UUID
    student_full_name: str
    relation: str
    status: GuardianLinkStatus
    confirmed_at: datetime | None
    created_at: datetime


__all__ = [
    "AcademicHeadUpdateRequest",
    "ActiveGroupRef",
    "ActiveTeacherRef",
    "GroupCreateRequest",
    "GroupEnrollRequest",
    "GroupResponse",
    "GroupScheduleSlotInput",
    "GroupScheduleSlotResponse",
    "GroupScheduleSlotsReplaceRequest",
    "GroupStatusChangeRequest",
    "GroupStudentResponse",
    "GroupTeacherAssignRequest",
    "GroupTeacherResponse",
    "GroupTransferRequest",
    "GroupUpdateRequest",
    "GuardianLinkCreateRequest",
    "GuardianLinkResponse",
    "PublicGroupTeacherRef",
    "PublicRecruitingGroupRef",
    "PublicScheduleSlotRef",
    "RateCoefficientUpdateRequest",
]
