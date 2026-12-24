"""
Схемы данных модуля organization: филиалы, доступы сотрудников и администрирование пользователей.
"""

from datetime import UTC, datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator, model_validator

from app.core import UserRole
from app.modules.identity import DeviceResponse

from .types import StaffAccessLevel


class VisibleBranches(BaseModel):
    """
    Результат вычисления видимых и управляемых филиалов пользователя.

    Attributes:
        visible: Множество UUID филиалов, доступных пользователю для чтения.
        manageable: Множество UUID филиалов, в которых пользователь может менять данные.

    Notes:
        Администратор с `has_all_branches=True` получает все филиалы в оба множества.

    Examples:
        >>> scope.manageable
        frozenset({branch_id})
    """

    model_config = ConfigDict(frozen=True)

    visible: frozenset[UUID]
    manageable: frozenset[UUID]


class BranchCreateRequest(BaseModel):
    """
    Тело запроса создания филиала.

    Attributes:
        name: Название филиала (1–200 символов).
        city: Город (обязателен для офлайн-филиала).
        address: Адрес филиала.
        phone: Контактный телефон.
        email: Контактный email.
        timezone: Часовой пояс IANA (например, `Europe/Moscow`).
        currency: Код валюты ISO 4217 (3 буквы).
        is_online: Признак онлайн-площадки.
        is_public: Признак показа филиала на публичном сайте.

    Notes:
        Создавать филиалы может только администратор.

    Examples:
        >>> BranchCreateRequest(name="Центр", city="Москва", timezone="Europe/Moscow", currency="RUB")
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    city: str | None = Field(default=None, max_length=120)
    address: str | None = Field(default=None, max_length=300)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    timezone: str = Field(min_length=1, max_length=64)
    currency: str = Field(min_length=3, max_length=3)
    is_online: bool = False
    is_public: bool = False


class BranchUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления филиала.

    Attributes:
        name: Новое название филиала.
        city: Новый город (можно передать `null` для онлайн-филиала).
        address: Новый адрес.
        phone: Новый контактный телефон.
        email: Новый контактный email.
        timezone: Новый часовой пояс IANA.
        currency: Новый код валюты ISO 4217.
        is_online: Новый признак онлайн-площадки.
        is_public: Новый признак публичности.

    Notes:
        Передаются только изменяемые поля; `closes_at` меняется отдельными
        операциями закрытия/открытия.

    Examples:
        >>> BranchUpdateRequest(is_public=True)
    """

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    city: str | None = Field(default=None, max_length=120)
    address: str | None = Field(default=None, max_length=300)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    timezone: str | None = Field(default=None, min_length=1, max_length=64)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    is_online: bool | None = None
    is_public: bool | None = None


class BranchCloseRequest(BaseModel):
    """
    Тело запроса закрытия филиала с датой.

    Attributes:
        closes_at: Дата и время закрытия; наивное время трактуется как UTC.

    Notes:
        Дата может быть в будущем; в момент наступления даты выполняется
        повторная проверка активных ресурсов фоновой задачей.

    Examples:
        >>> BranchCloseRequest(closes_at="2027-01-01T00:00:00Z")
    """

    model_config = ConfigDict(extra="forbid")

    closes_at: datetime

    @field_validator("closes_at")
    @classmethod
    def normalize_closes_at(cls, value: datetime) -> datetime:
        """
        Приводит дату закрытия к UTC.

        Args:
            value: Дата и время из запроса.

        Returns:
            datetime: Время в UTC с информацией о часовом поясе.

        Notes:
            Наивное значение считается UTC; значение с поясом переводится в UTC.

        Examples:
            >>> BranchCloseRequest.normalize_closes_at(datetime(2027, 1, 1))
            datetime.datetime(2027, 1, 1, 0, 0, tzinfo=datetime.timezone.utc)
        """

        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)

        return value.astimezone(UTC)


class BranchResponse(BaseModel):
    """
    Представление филиала в ответах API.

    Attributes:
        id: UUID филиала.
        name: Название филиала.
        city: Город филиала.
        address: Адрес филиала.
        phone: Контактный телефон.
        email: Контактный email.
        timezone: Часовой пояс IANA.
        currency: Код валюты ISO 4217.
        is_online: Признак онлайн-площадки.
        is_public: Признак публичности филиала.
        closes_at: Дата и время закрытия в UTC (`null` — филиал открыт).
        is_closed: Вычисляемый признак наступления даты закрытия.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        `is_closed` вычисляется по `closes_at` на момент сериализации ответа.

    Examples:
        >>> BranchResponse.model_validate(branch)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    city: str | None
    address: str | None
    phone: str | None
    email: str | None
    timezone: str
    currency: str
    is_online: bool
    is_public: bool
    closes_at: datetime | None
    created_at: datetime
    updated_at: datetime

    @computed_field(description="Признак фактического закрытия филиала.")  # type: ignore[prop-decorator]
    @property
    def is_closed(self) -> bool:
        """
        Проверяет, наступила ли дата закрытия филиала.

        Returns:
            bool: `True`, если `closes_at` задана и не позже текущего времени UTC.

        Notes:
            Используется для наглядности ответа; публичность также проверяется
            отдельно по условию `is_public and not is_closed`.

        Examples:
            >>> branch_response.is_closed
            False
        """
        return self.closes_at is not None and self.closes_at <= datetime.now(UTC)


class BranchFeatureUpdateRequest(BaseModel):
    """
    Тело запроса включения или выключения feature-флага филиала.

    Attributes:
        enabled: Новое состояние флага.

    Notes:
        Ключ флага передаётся в пути и проверяется по шаблону.

    Examples:
        >>> BranchFeatureUpdateRequest(enabled=True)
    """

    model_config = ConfigDict(extra="forbid")

    enabled: bool


class BranchFeatureResponse(BaseModel):
    """
    Представление feature-флага филиала.

    Attributes:
        feature_key: Ключ feature-флага.
        enabled: Текущее состояние флага.

    Notes:
        Неизвестные ключи допускаются для расширяемости без релиза.

    Examples:
        >>> BranchFeatureResponse(feature_key="debt_on_uncharged_attendance", enabled=True)
    """

    feature_key: str
    enabled: bool


class StaffAccessCreateRequest(BaseModel):
    """
    Тело запроса назначения сотрудника в филиал.

    Attributes:
        user_id: UUID существующего сотрудника.
        access_level: Уровень доступа (`view` или `manage`).
        is_remote: Признак удалённой работы сотрудника в филиале.

    Notes:
        Пара `(user_id, branch_id)` уникальна; повторное назначение даёт `409`.

    Examples:
        >>> StaffAccessCreateRequest(user_id=user_id, access_level=StaffAccessLevel.MANAGE)
    """

    model_config = ConfigDict(extra="forbid")

    user_id: UUID
    access_level: StaffAccessLevel = StaffAccessLevel.VIEW
    is_remote: bool = False


class StaffAccessUpdateRequest(BaseModel):
    """
    Тело запроса изменения доступа сотрудника к филиалу.

    Attributes:
        access_level: Новый уровень доступа.
        is_remote: Новый признак удалённой работы.

    Notes:
        Нужно передать хотя бы одно поле.

    Examples:
        >>> StaffAccessUpdateRequest(is_remote=True)
    """

    model_config = ConfigDict(extra="forbid")

    access_level: StaffAccessLevel | None = None
    is_remote: bool | None = None

    @model_validator(mode="after")
    def validate_not_empty(self) -> Self:
        """
        Проверяет, что передан хотя бы один изменяемый атрибут.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если оба поля отсутствуют.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> StaffAccessUpdateRequest(access_level="manage")
        """

        if self.access_level is None and self.is_remote is None:
            raise ValueError("Нужно передать хотя бы одно поле доступа.")

        return self


class StaffAccessResponse(BaseModel):
    """
    Представление доступа сотрудника к филиалу.

    Attributes:
        id: UUID записи `staff_branch_access`.
        user_id: UUID сотрудника.
        email: Email сотрудника.
        full_name: Полное имя сотрудника.
        role: Основная роль сотрудника.
        access_level: Уровень доступа к филиалу.
        is_remote: Признак удалённой работы.
        created_at: Время создания назначения (UTC).

    Notes:
        Возвращается в списке сотрудников филиала и при создании/изменении доступа.

    Examples:
        >>> StaffAccessResponse.model_validate(access)
    """

    id: UUID
    user_id: UUID
    email: str
    full_name: str
    role: UserRole
    access_level: StaffAccessLevel
    is_remote: bool
    created_at: datetime


class BranchResourceGroup(BaseModel):
    """
    Описание активной группы, блокирующей закрытие филиала.

    Attributes:
        id: UUID группы.
        title: Название группы.
        status: Статус группы (`recruiting` или `active`).

    Notes:
        Включается в `details.groups` ошибки `branch_has_active_resources`.

    Examples:
        >>> BranchResourceGroup(id=group_id, title="B1", status="active")
    """

    id: UUID
    title: str
    status: str


class BranchResourceTeacher(BaseModel):
    """
    Описание активного назначения преподавателя, блокирующего закрытие филиала.

    Attributes:
        id: UUID записи `group_teachers`.
        group_id: UUID группы.
        teacher_id: UUID преподавателя.

    Notes:
        Включается в `details.teachers` ошибки `branch_has_active_resources`.

    Examples:
        >>> BranchResourceTeacher(id=assignment_id, group_id=group_id, teacher_id=teacher_id)
    """

    id: UUID
    group_id: UUID
    teacher_id: UUID


class BranchActiveResources(BaseModel):
    """
    Активные ресурсы филиала, препятствующие его закрытию.

    Attributes:
        groups: Активные группы (`recruiting`/`active`).
        teachers: Активные назначения преподавателей.

    Notes:
        Если оба списка пусты, филиал можно закрыть.

    Examples:
        >>> resources.is_empty()
    """

    groups: list[BranchResourceGroup]
    teachers: list[BranchResourceTeacher]

    def is_empty(self) -> bool:
        """
        Проверяет отсутствие активных ресурсов.

        Returns:
            bool: `True`, если нет ни активных групп, ни преподавателей.

        Notes:
            Используется при проверке закрытия филиала.

        Examples:
            >>> BranchActiveResources(groups=[], teachers=[]).is_empty()
            True
        """
        return not self.groups and not self.teachers


class AdminUserCreateRequest(BaseModel):
    """
    Тело запроса создания пользователя администратором или директором.

    Attributes:
        email: Email нового пользователя.
        password: Пароль (минимум 15 символов).
        full_name: Полное имя (1–200 символов).
        role: Роль создаваемого пользователя.
        branch_id: Необязательный UUID филиала для назначения доступа.
        access_level: Уровень доступа к филиалу (по умолчанию `manage`).
        is_remote: Признак удалённой работы в филиале.

    Notes:
        Директор может создавать только сотрудников (не `admin`) в своих
        управляемых филиалах; при одном доступном филиале `branch_id` можно опустить.

    Examples:
        >>> AdminUserCreateRequest(
        ...     email="t@example.com",
        ...     password="valid-password-123",
        ...     full_name="Учитель",
        ...     role="teacher",
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str
    full_name: str = Field(min_length=1, max_length=200)
    role: UserRole
    branch_id: UUID | None = None
    access_level: StaffAccessLevel = StaffAccessLevel.MANAGE
    is_remote: bool = False


class AdminUserUpdateRequest(BaseModel):
    """
    Тело запроса изменения пользователя администратором или директором.

    Attributes:
        full_name: Новое полное имя.
        role: Новая роль.
        is_active: Новый признак активности.
        password: Новый пароль для сброса.

    Notes:
        Нужно передать хотя бы одно поле; защита последнего администратора
        не позволяет сменить его роль или деактивировать.

    Examples:
        >>> AdminUserUpdateRequest(is_active=False)
    """

    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    role: UserRole | None = None
    is_active: bool | None = None
    password: str | None = None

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
            >>> AdminUserUpdateRequest(role="teacher")
        """

        if self.full_name is None and self.role is None and self.is_active is None and self.password is None:
            raise ValueError("Нужно передать хотя бы одно поле пользователя.")

        return self


class AdminUserResponse(BaseModel):
    """
    Представление пользователя в административных ответах.

    Attributes:
        id: UUID пользователя.
        email: Email пользователя.
        role: Основная роль пользователя.
        full_name: Полное имя пользователя.
        locale: Язык интерфейса пользователя.
        is_active: Признак активности учётной записи.
        has_all_branches: Признак доступа ко всем филиалам.
        mfa_enabled: Признак включения MFA.
        created_at: Время создания записи (UTC).

    Notes:
        Не содержит `password_hash` и других секретных данных.

    Examples:
        >>> AdminUserResponse.model_validate(user)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    role: UserRole
    full_name: str
    locale: str
    is_active: bool
    has_all_branches: bool
    mfa_enabled: bool
    created_at: datetime


class AdminUserListResponse(BaseModel):
    """
    Страница списка пользователей для административного API.

    Attributes:
        items: Пользователи текущей страницы.
        total: Общее количество подходящих пользователей.
        page: Номер страницы (с 1).
        page_size: Размер страницы (1–100).

    Notes:
        Использует офсетную пагинацию согласно §19.1 спецификации.

    Examples:
        >>> AdminUserListResponse(items=[], total=0, page=1, page_size=20)
    """

    items: list[AdminUserResponse]
    total: int
    page: int
    page_size: int


class AdminUserExportResponse(BaseModel):
    """
    Экспорт персональных данных пользователя для административного API.

    Attributes:
        user: Основные данные пользователя.
        staff_access: Назначения в видимые филиалы.
        devices: Зарегистрированные устройства пользователя.

    Notes:
        Не содержит `password_hash`, токенов и FCM-токенов устройств.

    Examples:
        >>> AdminUserExportResponse(user=user_response, staff_access=[], devices=[])
    """

    user: AdminUserResponse
    staff_access: list[StaffAccessResponse]
    devices: list[DeviceResponse]


__all__ = [
    "AdminUserCreateRequest",
    "AdminUserExportResponse",
    "AdminUserListResponse",
    "AdminUserResponse",
    "AdminUserUpdateRequest",
    "BranchActiveResources",
    "BranchCloseRequest",
    "BranchCreateRequest",
    "BranchFeatureResponse",
    "BranchFeatureUpdateRequest",
    "BranchResourceGroup",
    "BranchResourceTeacher",
    "BranchResponse",
    "BranchUpdateRequest",
    "StaffAccessCreateRequest",
    "StaffAccessResponse",
    "StaffAccessUpdateRequest",
    "VisibleBranches",
]
