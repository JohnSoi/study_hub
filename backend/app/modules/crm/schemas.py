"""
Схемы данных модуля crm: лиды, назначение, принятие и отклонение.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .types import LeadSource, LeadStatus


class LeadCreateRequest(BaseModel):
    """
    Тело запроса создания лида сотрудником.

    Attributes:
        name: Имя заявителя (1–200 символов).
        phone: Телефон (шифруется при сохранении).
        email: Email заявителя.
        source: Источник лида (`site`/`manager`/`referral`/`other`).
        course_id: Необязательный UUID интересующего курса.
        branch_id: Необязательный UUID филиала.
        assigned_manager_id: Необязательный UUID назначенного менеджера.
        comment: Необязательный комментарий.

    Notes:
        Нужно указать хотя бы один контакт — телефон или email.

    Examples:
        >>> LeadCreateRequest(name="Иван", phone="+79001234567", branch_id=branch_id)
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=64)
    email: str | None = Field(default=None, max_length=320)
    source: LeadSource = LeadSource.MANAGER
    course_id: UUID | None = None
    branch_id: UUID | None = None
    assigned_manager_id: UUID | None = None
    comment: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def validate_contact(self) -> "LeadCreateRequest":
        """
        Проверяет наличие хотя бы одного контакта лида.

        Returns:
            LeadCreateRequest: Проверенная модель запроса.

        Raises:
            ValueError: Если не указаны ни телефон, ни email.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> LeadCreateRequest(name="Иван", email="ivan@example.com")
        """

        has_phone: bool = bool(self.phone and self.phone.strip())
        has_email: bool = bool(self.email and self.email.strip())

        if not has_phone and not has_email:
            raise ValueError("Укажите телефон или email.")

        return self


class LeadUpdateRequest(BaseModel):
    """
    Тело запроса частичного обновления лида.

    Attributes:
        name: Новое имя заявителя.
        phone: Новый телефон (шифруется).
        email: Новый email.
        course_id: Новая тема/курс (UUID курса).
        branch_id: Новый филиал.
        comment: Новый комментарий.
        status: Новый статус воронки (кроме `accepted`/`rejected`).

    Notes:
        Статусы `accepted` и `rejected` меняются отдельными эндпоинтами
        `/accept` и `/reject`.

    Examples:
        >>> LeadUpdateRequest(status="contacted", comment="Созвонились")
    """

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=64)
    email: str | None = Field(default=None, max_length=320)
    course_id: UUID | None = None
    branch_id: UUID | None = None
    comment: str | None = Field(default=None, max_length=2000)
    status: LeadStatus | None = None


class LeadAssignRequest(BaseModel):
    """
    Тело запроса назначения менеджера на лид.

    Attributes:
        manager_id: UUID менеджера.

    Notes:
        Менеджер должен быть активным и иметь доступ к филиалу лида.

    Examples:
        >>> LeadAssignRequest(manager_id=manager_id)
    """

    model_config = ConfigDict(extra="forbid")

    manager_id: UUID


class LeadRejectRequest(BaseModel):
    """
    Тело запроса отклонения лида.

    Attributes:
        reason: Необязательная причина отклонения.

    Notes:
        Причина сохраняется в комментарии лида.

    Examples:
        >>> LeadRejectRequest(reason="Не отвечает")
    """

    model_config = ConfigDict(extra="forbid")

    reason: str | None = Field(default=None, max_length=1000)


class LeadAcceptRequest(BaseModel):
    """
    Тело запроса принятия лида и зачисления студента.

    Attributes:
        group_id: UUID группы для зачисления.
        subscription_plan_id: Необязательный UUID тарифа; по умолчанию берётся
            активный тариф курса в филиале группы.
        due_at: Необязательный срок оплаты выставленного счёта.
        email: Email для создания аккаунта, если у лида его нет.
        password: Необязательный пароль нового аккаунта; при отсутствии
            генерируется временный пароль.

    Notes:
        Принятие создаёт аккаунт студента (если его нет), зачисляет в группу,
        выставляет счёт и начисляет фикс менеджеру.

    Examples:
        >>> LeadAcceptRequest(group_id=group_id, subscription_plan_id=plan_id)
    """

    model_config = ConfigDict(extra="forbid")

    group_id: UUID
    subscription_plan_id: UUID | None = None
    due_at: datetime | None = None
    email: str | None = Field(default=None, max_length=320)
    password: str | None = Field(default=None, max_length=128)


class LeadResponse(BaseModel):
    """
    Представление лида для сотрудника CRM.

    Attributes:
        id: UUID лида.
        name: Имя заявителя.
        phone: Расшифрованный телефон или `null`.
        email: Email заявителя.
        source: Источник лида.
        course_id: UUID интересующего курса или `null`.
        branch_id: UUID филиала или `null`.
        status: Статус лида в воронке.
        assigned_manager_id: UUID назначенного менеджера или `null`.
        student_id: UUID созданного студента после принятия.
        group_id: UUID группы после принятия.
        comment: Комментарий менеджера.
        created_via: Источник создания записи.
        anonymized_at: Время обезличивания данных (UTC).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Телефон расшифровывается только для авторизованных сотрудников CRM.

    Examples:
        >>> LeadResponse(...)
    """

    id: UUID
    name: str
    phone: str | None
    email: str | None
    source: LeadSource
    course_id: UUID | None
    branch_id: UUID | None
    status: LeadStatus
    assigned_manager_id: UUID | None
    student_id: UUID | None
    group_id: UUID | None
    comment: str | None
    created_via: str
    anonymized_at: datetime | None
    created_at: datetime
    updated_at: datetime


class LeadAcceptResponse(BaseModel):
    """
    Результат принятия лида: студент, зачисление, счёт.

    Attributes:
        lead: Обновлённый лид в статусе `accepted`.
        student_id: UUID студента (существующего или созданного).
        group_id: UUID группы зачисления.
        invoice_id: UUID выставленного счёта.
        temporary_password: Сгенерированный пароль нового аккаунта или `null`.

    Notes:
        Временный пароль возвращается один раз, если аккаунт был создан без
        переданного пароля.

    Examples:
        >>> LeadAcceptResponse(...)
    """

    lead: LeadResponse
    student_id: UUID
    group_id: UUID
    invoice_id: UUID
    temporary_password: str | None


__all__ = [
    "LeadAcceptRequest",
    "LeadAcceptResponse",
    "LeadAssignRequest",
    "LeadCreateRequest",
    "LeadRejectRequest",
    "LeadResponse",
    "LeadUpdateRequest",
]
