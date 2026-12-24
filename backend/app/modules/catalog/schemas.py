"""
Схемы данных модуля catalog: курсы, планы, тарифы и профили преподавателей.
"""

from datetime import UTC, datetime
from typing import Any, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core import Locale

from .consts import TIME_PATTERN
from .types import CourseDelivery, CourseStatus


def _validate_start_times(values: list[str]) -> list[str]:
    """Проверяет формат допустимых времён начала и убирает дубли."""
    cleaned: list[str] = []

    for value in values:
        stripped: str = value.strip()

        if TIME_PATTERN.fullmatch(stripped) is None:
            raise ValueError("Время должно быть в формате HH:MM.")

        if stripped not in cleaned:
            cleaned.append(stripped)

    return cleaned


class CourseTranslationInput(BaseModel):
    """
    Перевод названия и описания курса.

    Attributes:
        locale: Локаль перевода (`ru` или `en`).
        title: Переведённое название курса.
        description: Переведённое описание курса.

    Notes:
        Пара `(course_id, locale)` уникальна в БД.

    Examples:
        >>> CourseTranslationInput(locale="en", title="English B1")
    """

    model_config = ConfigDict(extra="forbid")

    locale: Locale
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None


class CourseCreateRequest(BaseModel):
    """
    Тело запроса создания курса.

    Attributes:
        title: Название курса (1–200 символов).
        slug: Необязательный slug; при отсутствии генерируется из названия.
        description: Описание курса.
        status: Статус курса (`draft`/`published`/`archived`).
        is_public: Признак публичности курса.
        delivery: Формат курса (`offline`/`online`).
        lesson_duration_minutes: Длительность занятия по умолчанию в минутах.
        allowed_start_times: Допустимые локальные времена начала занятий (HH:MM).
        meeting_link_lead_minutes: Срок публикации онлайн-ссылки до старта (мин).
        owner_id: Необязательный UUID владельца курса (только для администратора).
        translations: Необязательные переводы курса.

    Notes:
        Создавать курсы могут администратор, директор и завуч.

    Examples:
        >>> CourseCreateRequest(title="Английский B1", delivery="offline")
    """

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=3, max_length=64)
    description: str | None = None
    status: CourseStatus = CourseStatus.DRAFT
    is_public: bool = False
    delivery: CourseDelivery = CourseDelivery.OFFLINE
    lesson_duration_minutes: int = Field(default=60, gt=0)
    allowed_start_times: list[str] = Field(default_factory=list)
    meeting_link_lead_minutes: int = Field(default=30, ge=0)
    owner_id: UUID | None = None
    translations: list[CourseTranslationInput] = Field(default_factory=list)

    @field_validator("allowed_start_times")
    @classmethod
    def validate_allowed_start_times(cls, values: list[str]) -> list[str]:
        """
        Проверяет допустимые времена начала занятий.

        Args:
            values: Список строк HH:MM.

        Returns:
            list[str]: Очищенный список без дублей.

        Raises:
            ValueError: Если время не соответствует формату HH:MM.

        Notes:
            Пустой список означает любое время начала.

        Examples:
            >>> CourseCreateRequest.validate_allowed_start_times(["09:00", "18:00"])
            ['09:00', '18:00']
        """
        return _validate_start_times(values)


class CourseUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления курса.

    Attributes:
        title: Новое название курса.
        slug: Новый уникальный slug.
        description: Новое описание.
        status: Новый статус курса.
        is_public: Новый признак публичности.
        delivery: Новый формат курса.
        lesson_duration_minutes: Новая длительность занятия по умолчанию.
        allowed_start_times: Новый список допустимых времён начала.
        meeting_link_lead_minutes: Новый срок публикации онлайн-ссылки.
        owner_id: Новый владелец курса (только администратор).
        translations: Обновляемые переводы курса.

    Notes:
        Передаются только изменяемые поля.

    Examples:
        >>> CourseUpdateRequest(is_public=True, status="published")
    """

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=3, max_length=64)
    description: str | None = None
    status: CourseStatus | None = None
    is_public: bool | None = None
    delivery: CourseDelivery | None = None
    lesson_duration_minutes: int | None = Field(default=None, gt=0)
    allowed_start_times: list[str] | None = None
    meeting_link_lead_minutes: int | None = Field(default=None, ge=0)
    owner_id: UUID | None = None
    translations: list[CourseTranslationInput] | None = None

    @field_validator("allowed_start_times")
    @classmethod
    def validate_allowed_start_times(cls, values: list[str] | None) -> list[str] | None:
        """
        Проверяет допустимые времена начала при обновлении.

        Args:
            values: Список строк HH:MM или `None`.

        Returns:
            list[str] | None: Очищенный список или `None`.

        Raises:
            ValueError: Если время не соответствует формату HH:MM.

        Notes:
            Вызывается Pydantic только при наличии поля.

        Examples:
            >>> CourseUpdateRequest.validate_allowed_start_times(["09:00"])
            ['09:00']
        """

        if values is None:
            return None

        return _validate_start_times(values)


class CourseResponse(BaseModel):
    """
    Представление курса в ответах API.

    Attributes:
        id: UUID курса.
        slug: Уникальный URL-идентификатор курса.
        title: Название курса.
        description: Описание курса.
        owner_id: UUID владельца курса.
        status: Статус курса.
        is_public: Признак публичности курса.
        delivery: Формат курса.
        lesson_duration_minutes: Длительность занятия по умолчанию (мин).
        allowed_start_times: Допустимые времена начала занятий.
        meeting_link_lead_minutes: Срок публикации онлайн-ссылки до старта (мин).
        created_via: Источник создания курса.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Детальный ответ дополнительно содержит переводы и темы плана.

    Examples:
        >>> CourseResponse.model_validate(course)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title: str
    description: str | None
    owner_id: UUID | None
    status: CourseStatus
    is_public: bool
    delivery: CourseDelivery
    lesson_duration_minutes: int
    allowed_start_times: list[str]
    meeting_link_lead_minutes: int
    created_via: str
    created_at: datetime
    updated_at: datetime


class CourseTranslationResponse(BaseModel):
    """
    Представление перевода курса.

    Attributes:
        locale: Локаль перевода.
        title: Переведённое название.
        description: Переведённое описание.

    Notes:
        Отдаётся в детальном ответе курса.

    Examples:
        >>> CourseTranslationResponse.model_validate(translation)
    """

    model_config = ConfigDict(from_attributes=True)

    locale: str
    title: str
    description: str | None


class CoursePlanItemCreateRequest(BaseModel):
    """
    Тело запроса добавления темы в план курса.

    Attributes:
        position: Позиция темы (1..N); при отсутствии — следующая в конце.
        title: Название темы.
        description: Описание темы.
        planned_minutes: Плановая длительность темы в минутах.
        materials: Ссылки на материалы темы (JSON-массив).

    Notes:
        Позиции в плане уникальны; пропуск позиций не допускается.

    Examples:
        >>> CoursePlanItemCreateRequest(title="Present Simple")
    """

    model_config = ConfigDict(extra="forbid")

    position: int | None = Field(default=None, ge=1)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    planned_minutes: int | None = Field(default=None, ge=1)
    materials: list[Any] = Field(default_factory=list)


class CoursePlanItemUpdateRequest(BaseModel):
    """
    Тело запроса изменения темы плана курса.

    Attributes:
        position: Новая позиция темы (1..N) с переупорядочиванием плана.
        title: Новое название темы.
        description: Новое описание темы.
        planned_minutes: Новая плановая длительность темы.
        materials: Новый список материалов темы.

    Notes:
        Нужно передать хотя бы одно поле.

    Examples:
        >>> CoursePlanItemUpdateRequest(title="Present Continuous")
    """

    model_config = ConfigDict(extra="forbid")

    position: int | None = Field(default=None, ge=1)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    planned_minutes: int | None = Field(default=None, ge=1)
    materials: list[Any] | None = None

    @model_validator(mode="after")
    def validate_not_empty(self) -> Self:
        """
        Проверяет, что передан хотя бы один изменяемый атрибут.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если все поля отсутствуют.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> CoursePlanItemUpdateRequest(planned_minutes=90)
        """

        if (
            self.position is None
            and self.title is None
            and self.description is None
            and self.planned_minutes is None
            and self.materials is None
        ):
            raise ValueError("Нужно передать хотя бы одно поле темы плана.")

        return self


class CoursePlanItemResponse(BaseModel):
    """
    Представление темы плана курса.

    Attributes:
        id: UUID темы плана.
        course_id: UUID курса.
        position: Позиция темы в плане.
        title: Название темы.
        description: Описание темы.
        planned_minutes: Плановая длительность темы в минутах.
        materials: Ссылки на материалы темы.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Порядок тем определяется полем `position`.

    Examples:
        >>> CoursePlanItemResponse.model_validate(item)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    course_id: UUID
    position: int
    title: str
    description: str | None
    planned_minutes: int | None
    materials: list[Any]
    created_at: datetime
    updated_at: datetime


class CourseDetailResponse(CourseResponse):
    """
    Детальное представление курса с переводами и планом.

    Attributes:
        translations: Переводы названия и описания курса.
        plan_items: Темы плана курса в строгом порядке.

    Notes:
        Наследует все поля `CourseResponse`.

    Examples:
        >>> CourseDetailResponse(**course_response.model_dump(), translations=[], plan_items=[])
    """

    translations: list[CourseTranslationResponse]
    plan_items: list[CoursePlanItemResponse]


class CoursePlanVersionResponse(BaseModel):
    """
    Представление опубликованной версии плана курса.

    Attributes:
        id: UUID версии плана.
        course_id: UUID курса.
        version: Номер версии (с 1).
        snapshot: Снимок тем плана (JSON-массив).
        published_at: Время публикации версии (UTC).
        published_by: UUID автора публикации.

    Notes:
        Активные группы фиксируют версию плана при старте.

    Examples:
        >>> CoursePlanVersionResponse.model_validate(version)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    course_id: UUID
    version: int
    snapshot: list[Any]
    published_at: datetime
    published_by: UUID | None


class SubscriptionPlanCreateRequest(BaseModel):
    """
    Тело запроса создания тарифа курса для филиала.

    Attributes:
        branch_id: UUID филиала.
        lessons_count: Количество занятий в тарифе.
        price_minor: Цена в минорных единицах валюты филиала.
        is_active: Признак активности тарифа.
        valid_from: Начало срока действия (UTC).
        valid_to: Окончание срока действия (UTC).

    Notes:
        Валюта берётся из филиала; изменение тарифа не меняет старые счета.

    Examples:
        >>> SubscriptionPlanCreateRequest(branch_id=branch_id, lessons_count=8, price_minor=800000)
    """

    model_config = ConfigDict(extra="forbid")

    branch_id: UUID
    lessons_count: int = Field(gt=0)
    price_minor: int = Field(ge=0)
    is_active: bool = True
    valid_from: datetime | None = None
    valid_to: datetime | None = None

    @field_validator("valid_from", "valid_to")
    @classmethod
    def normalize_datetime(cls, value: datetime | None) -> datetime | None:
        """
        Приводит дату срока действия тарифа к UTC.

        Args:
            value: Дата и время или `None`.

        Returns:
            datetime | None: Время в UTC с часовым поясом.

        Notes:
            Наивные значения трактуются как UTC.

        Examples:
            >>> SubscriptionPlanCreateRequest.normalize_datetime(datetime(2027, 1, 1))
            datetime.datetime(2027, 1, 1, 0, 0, tzinfo=datetime.timezone.utc)
        """

        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)

        return value.astimezone(UTC)

    @model_validator(mode="after")
    def validate_valid_window(self) -> Self:
        """
        Проверяет корректность окна действия тарифа.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если `valid_to` не позже `valid_from`.

        Notes:
            Проверка выполняется только при наличии обеих дат.

        Examples:
            >>> SubscriptionPlanCreateRequest.validate_valid_window()
        """

        if self.valid_from is not None and self.valid_to is not None and self.valid_to <= self.valid_from:
            raise ValueError("Дата окончания тарифа должна быть позже даты начала.")

        return self


class SubscriptionPlanResponse(BaseModel):
    """
    Представление тарифа курса в филиале.

    Attributes:
        id: UUID тарифа.
        course_id: UUID курса.
        branch_id: UUID филиала.
        lessons_count: Количество занятий.
        price_minor: Цена в минорных единицах.
        currency: Код валюты ISO 4217.
        is_active: Признак активности тарифа.
        valid_from: Начало срока действия (UTC).
        valid_to: Окончание срока действия (UTC).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Возвращается в списке тарифов курса и в публичном каталоге (без служебных полей).

    Examples:
        >>> SubscriptionPlanResponse.model_validate(plan)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    course_id: UUID
    branch_id: UUID
    lessons_count: int
    price_minor: int
    currency: str
    is_active: bool
    valid_from: datetime | None
    valid_to: datetime | None
    created_at: datetime
    updated_at: datetime


class TeacherProfileUpdateRequest(BaseModel):
    """
    Тело запроса обновления профиля преподавателя.

    Attributes:
        display_name: Отображаемое имя преподавателя.
        bio: Биография для публичного профиля.
        photo_key: Ключ хранения фото.

    Notes:
        Флаг публичности в этот запрос не входит и меняется отдельными
        эндпоинтами публикации (`extra="forbid"`).

    Examples:
        >>> TeacherProfileUpdateRequest(display_name="Иван Иванов", bio="Преподаватель английского")
    """

    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=200)
    bio: str | None = None
    photo_key: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_not_empty(self) -> Self:
        """
        Проверяет, что передан хотя бы один изменяемый атрибут.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если все поля отсутствуют.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> TeacherProfileUpdateRequest(bio="Новая биография")
        """

        if self.display_name is None and self.bio is None and self.photo_key is None:
            raise ValueError("Нужно передать хотя бы одно поле профиля преподавателя.")

        return self


class TeacherProfileResponse(BaseModel):
    """
    Представление профиля преподавателя в API.

    Attributes:
        id: UUID профиля.
        user_id: UUID преподавателя-пользователя.
        display_name: Отображаемое имя.
        bio: Биография.
        photo_key: Ключ хранения фото.
        is_public: Признак публикации профиля.
        published_by: UUID пользователя, опубликовавшего профиль.
        published_at: Время публикации (UTC).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Публикация доступна только завучу, директору и администратору.

    Examples:
        >>> TeacherProfileResponse.model_validate(profile)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    display_name: str
    bio: str | None
    photo_key: str | None
    is_public: bool
    published_by: UUID | None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


__all__ = [
    "CourseCreateRequest",
    "CourseDetailResponse",
    "CoursePlanItemCreateRequest",
    "CoursePlanItemResponse",
    "CoursePlanItemUpdateRequest",
    "CoursePlanVersionResponse",
    "CourseResponse",
    "CourseTranslationInput",
    "CourseTranslationResponse",
    "CourseUpdateRequest",
    "SubscriptionPlanCreateRequest",
    "SubscriptionPlanResponse",
    "TeacherProfileResponse",
    "TeacherProfileUpdateRequest",
]
