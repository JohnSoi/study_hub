"""
Публичные whitelist-DTO модуля public (только безопасные поля).
"""

from datetime import date, datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.modules.catalog.types import CourseDelivery
from app.modules.crm.types import LeadStatus
from app.modules.feedback.types import ModerationStatus


class PublicBranchResponse(BaseModel):
    """
    Публичное представление филиала.

    Attributes:
        id: UUID филиала.
        name: Название филиала.
        city: Город филиала.
        address: Адрес филиала.
        timezone: Часовой пояс IANA.
        is_online: Признак онлайн-площадки.

    Notes:
        Контактные данные (телефон, email) в публичный DTO не включаются.

    Examples:
        >>> PublicBranchResponse(
        ...     id=branch_id,
        ...     name="Центр",
        ...     city="Москва",
        ...     address=None,
        ...     timezone="Europe/Moscow",
        ...     is_online=False,
        ... )
    """

    id: UUID
    name: str
    city: str | None
    address: str | None
    timezone: str
    is_online: bool


class PublicTeacherShort(BaseModel):
    """
    Краткая ссылка на публичного преподавателя в карточке курса.

    Attributes:
        id: UUID преподавателя (user_id).
        display_name: Отображаемое имя.
        photo_key: Ключ хранения фото.

    Notes:
        Не содержит контактов, ставок и нагрузки.

    Examples:
        >>> PublicTeacherShort(id=user_id, display_name="Иван Иванов", photo_key=None)
    """

    id: UUID
    display_name: str
    photo_key: str | None


class PublicTeacherResponse(BaseModel):
    """
    Публичный профиль преподавателя.

    Attributes:
        id: UUID преподавателя (user_id).
        display_name: Отображаемое имя.
        bio: Биография.
        photo_key: Ключ хранения фото.

    Notes:
        Показывается только опубликованный профиль с публичной активностью.

    Examples:
        >>> PublicTeacherResponse(id=user_id, display_name="Иван Иванов", bio="...", photo_key=None)
    """

    id: UUID
    display_name: str
    bio: str | None
    photo_key: str | None


class PublicPrice(BaseModel):
    """
    Публичная цена тарифа курса в филиале.

    Attributes:
        branch_id: UUID филиала.
        city: Город филиала.
        lessons_count: Количество занятий в тарифе.
        price_minor: Цена в минорных единицах.
        currency: Код валюты ISO 4217.

    Notes:
        Содержит только публичную цену, без служебных полей тарифа.

    Examples:
        >>> PublicPrice(branch_id=branch_id, city="Москва", lessons_count=8, price_minor=800000, currency="RUB")
    """

    branch_id: UUID
    city: str | None
    lessons_count: int
    price_minor: int
    currency: str


class PublicPlanItem(BaseModel):
    """
    Публичная тема учебного плана курса.

    Attributes:
        position: Позиция темы в плане.
        title: Название темы.
        description: Описание темы.
        planned_minutes: Плановая длительность темы в минутах.

    Notes:
        Темы отдаются в строгом порядке позиций.

    Examples:
        >>> PublicPlanItem(position=1, title="Present Simple", description=None, planned_minutes=60)
    """

    position: int
    title: str
    description: str | None
    planned_minutes: int | None


class PublicCourseCard(BaseModel):
    """
    Краткая карточка публичного курса в каталоге.

    Attributes:
        id: UUID курса.
        slug: URL-идентификатор курса.
        title: Название курса (локализованное).
        description: Описание курса (локализованное).
        delivery: Формат курса.
        lesson_duration_minutes: Длительность занятия по умолчанию (мин).

    Notes:
        Не содержит служебных полей, владельца и ставок.

    Examples:
        >>> PublicCourseCard(
        ...     id=course_id,
        ...     slug="english-b1",
        ...     title="English B1",
        ...     description=None,
        ...     delivery="offline",
        ...     lesson_duration_minutes=60,
        ... )
    """

    id: UUID
    slug: str
    title: str
    description: str | None
    delivery: CourseDelivery
    lesson_duration_minutes: int


class PublicCourseDetailResponse(PublicCourseCard):
    """
    Детальная карточка публичного курса.

    Attributes:
        plan: Темы учебного плана в порядке прохождения.
        prices: Цены тарифов по публичным открытым филиалам.
        teachers: Публичные преподаватели курса.

    Notes:
        Наследует поля `PublicCourseCard`; контакты и ставки не включаются.

    Examples:
        >>> PublicCourseDetailResponse(...)
    """

    plan: list[PublicPlanItem]
    prices: list[PublicPrice]
    teachers: list[PublicTeacherShort]


class PublicScheduleSlot(BaseModel):
    """
    Публичный слот шаблона расписания группы.

    Attributes:
        weekday: День недели (1–7).
        starts_local_time: Локальное время начала в формате HH:MM.
        duration_minutes: Длительность занятия в минутах.
        format: Формат занятия.
        location: Аудитория или место проведения.

    Notes:
        Отображается в «Ближайших наборах».

    Examples:
        >>> PublicScheduleSlot(
        ...     weekday=1,
        ...     starts_local_time="18:00",
        ...     duration_minutes=60,
        ...     format="offline",
        ...     location=None,
        ... )
    """

    weekday: int
    starts_local_time: str
    duration_minutes: int
    format: str
    location: str | None


class PublicUpcomingGroupResponse(BaseModel):
    """
    Публичная карточка ближайшего набора группы.

    Attributes:
        id: UUID группы.
        course_id: UUID курса.
        course_slug: Slug курса.
        course_title: Название курса.
        branch_id: UUID филиала.
        branch_city: Город филиала.
        title: Название группы.
        start_date: Дата старта группы.
        schedule: Слоты расписания.
        free_places: Количество свободных мест.

    Notes:
        Точное число записанных студентов не раскрывается.

    Examples:
        >>> PublicUpcomingGroupResponse(...)
    """

    id: UUID
    course_id: UUID
    course_slug: str
    course_title: str
    branch_id: UUID
    branch_city: str | None
    title: str
    start_date: date
    schedule: list[PublicScheduleSlot]
    free_places: int


class PublicLeadCreateRequest(BaseModel):
    """
    Тело публичной заявки на обучение.

    Attributes:
        name: Имя заявителя.
        phone: Телефон заявителя (опционально).
        email: Email заявителя (опционально).
        course_id: Необязательный UUID интересующего курса.
        branch_id: Необязательный UUID филиала.
        comment: Необязательный комментарий.

    Notes:
        Нужно указать телефон или email; аккаунт студента не создаётся.

    Examples:
        >>> PublicLeadCreateRequest(name="Иван", phone="+79990000000")
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    course_id: UUID | None = None
    branch_id: UUID | None = None
    comment: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def validate_contact(self) -> Self:
        """
        Проверяет наличие хотя бы одного контакта.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если не указан ни телефон, ни email.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> PublicLeadCreateRequest.validate_contact()
        """
        has_phone: bool = bool(self.phone and self.phone.strip())
        has_email: bool = self.email is not None

        if not has_phone and not has_email:
            raise ValueError("Укажите телефон или email.")

        return self


class PublicLeadCreatedResponse(BaseModel):
    """
    Ответ на создание публичной заявки.

    Attributes:
        id: UUID созданного лида.
        status: Статус лида (обычно `new`).

    Notes:
        Персональные данные в ответе не возвращаются.

    Examples:
        >>> PublicLeadCreatedResponse(id=lead_id, status=LeadStatus.NEW.value)
    """

    id: UUID
    status: LeadStatus


class PublicReviewResponse(BaseModel):
    """
    Публичное представление одобренного отзыва о курсе.

    Attributes:
        id: UUID отзыва.
        course_id: UUID курса.
        course_title: Название курса.
        author_name: Отображаемое имя автора (или «Студент»).
        rating: Оценка курса 1–5.
        text: Текст отзыва.
        created_at: Время создания отзыва (UTC).

    Notes:
        В публичную выдачу попадают только отзывы `approved` с `is_public`.

    Examples:
        >>> PublicReviewResponse(...)
    """

    id: UUID
    course_id: UUID
    course_title: str
    author_name: str
    rating: int
    text: str
    created_at: datetime


class PublicReviewCreateRequest(BaseModel):
    """
    Тело запроса отзыва о курсе из публичного интерфейса.

    Attributes:
        course_id: UUID курса.
        rating: Оценка курса 1–5.
        text: Текст отзыва.

    Notes:
        Доступно только авторизованному студенту с записью на курс; отзыв
        проходит модерацию.

    Examples:
        >>> PublicReviewCreateRequest(course_id=course_id, rating=5, text="Отличный курс")
    """

    model_config = ConfigDict(extra="forbid")

    course_id: UUID
    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=1, max_length=5000)


class PublicReviewCreatedResponse(BaseModel):
    """
    Ответ на создание отзыва из публичного интерфейса.

    Attributes:
        id: UUID созданного отзыва.
        status: Начальный статус модерации (`pending`).

    Notes:
        Публикация происходит только после одобрения модератором.

    Examples:
        >>> PublicReviewCreatedResponse(id=review_id, status=ModerationStatus.PENDING)
    """

    id: UUID
    status: ModerationStatus


__all__ = [
    "PublicBranchResponse",
    "PublicCourseCard",
    "PublicCourseDetailResponse",
    "PublicLeadCreateRequest",
    "PublicLeadCreatedResponse",
    "PublicPlanItem",
    "PublicPrice",
    "PublicReviewCreateRequest",
    "PublicReviewCreatedResponse",
    "PublicReviewResponse",
    "PublicScheduleSlot",
    "PublicTeacherResponse",
    "PublicTeacherShort",
    "PublicUpcomingGroupResponse",
]
