"""
Схемы данных модуля compensation: ставки, правила, начисления и периоды.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from .types import AccrualSourceType, AccrualStatus, PayrollPeriodStatus, RecipientType


class TeacherRateCreateRequest(BaseModel):
    """
    Тело запроса создания ставки преподавателя.

    Attributes:
        course_id: Необязательный UUID курса; `null` — базовая ставка.
        amount_minor: Ставка за занятие в минорных единицах.
        currency: Код валюты ISO 4217 (по умолчанию RUB).
        valid_from: Необязательное начало действия ставки.
        valid_to: Необязательное окончание действия ставки.

    Notes:
        Приоритет выбора — ставка для курса, затем базовая (`course_id = null`).

    Examples:
        >>> TeacherRateCreateRequest(course_id=course_id, amount_minor=500000, currency="RUB")
    """

    model_config = ConfigDict(extra="forbid")

    course_id: UUID | None = None
    amount_minor: int = Field(ge=0)
    currency: str = Field(default="RUB", min_length=3, max_length=3)
    valid_from: datetime | None = None
    valid_to: datetime | None = None


class TeacherRateResponse(BaseModel):
    """
    Представление ставки преподавателя.

    Attributes:
        id: UUID ставки.
        teacher_id: UUID преподавателя.
        course_id: UUID курса или `null` для базовой ставки.
        amount_minor: Ставка за занятие в минорных единицах.
        currency: Код валюты ISO 4217.
        valid_from: Начало действия ставки (UTC).
        valid_to: Окончание действия ставки (UTC) или `null`.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Ставка применяется при начислении за проведённое занятие.

    Examples:
        >>> TeacherRateResponse.model_validate(rate)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    teacher_id: UUID
    course_id: UUID | None
    amount_minor: int
    currency: str
    valid_from: datetime
    valid_to: datetime | None
    created_at: datetime
    updated_at: datetime


class ManagerRuleCreateRequest(BaseModel):
    """
    Тело запроса создания правила оплаты менеджера.

    Attributes:
        manager_id: UUID менеджера.
        branch_id: UUID филиала.
        fixed_per_accepted_minor: Фикс за принятого студента.
        percent_first_payment_bp: Процент первого платежа в базисных пунктах.
        retention_bonus_minor: Бонус за удержание студента.
        retention_months: Срок удержания для бонуса в месяцах.
        valid_from: Необязательное начало действия правила.
        valid_to: Необязательное окончание действия правила.

    Notes:
        Все суммы неотрицательны; процент ограничен 0..10000 (0–100%).

    Examples:
        >>> ManagerRuleCreateRequest(
        ...     manager_id=manager_id,
        ...     branch_id=branch_id,
        ...     fixed_per_accepted_minor=100000,
        ...     percent_first_payment_bp=500,
        ...     retention_bonus_minor=50000,
        ...     retention_months=3,
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    manager_id: UUID
    branch_id: UUID
    fixed_per_accepted_minor: int = Field(default=0, ge=0)
    percent_first_payment_bp: int = Field(default=0, ge=0, le=10000)
    retention_bonus_minor: int = Field(default=0, ge=0)
    retention_months: int = Field(default=0, ge=0)
    valid_from: datetime | None = None
    valid_to: datetime | None = None


class ManagerRuleResponse(BaseModel):
    """
    Представление правила оплаты менеджера.

    Attributes:
        id: UUID правила.
        manager_id: UUID менеджера.
        branch_id: UUID филиала.
        fixed_per_accepted_minor: Фикс за принятого студента.
        percent_first_payment_bp: Процент первого платежа в базисных пунктах.
        retention_bonus_minor: Бонус за удержание студента.
        retention_months: Срок удержания для бонуса в месяцах.
        valid_from: Начало действия правила (UTC).
        valid_to: Окончание действия правила (UTC) или `null`.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Применяется при начислении менеджеру по трём видам вознаграждения.

    Examples:
        >>> ManagerRuleResponse.model_validate(rule)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    manager_id: UUID
    branch_id: UUID
    fixed_per_accepted_minor: int
    percent_first_payment_bp: int
    retention_bonus_minor: int
    retention_months: int
    valid_from: datetime
    valid_to: datetime | None
    created_at: datetime
    updated_at: datetime


class PayrollAccrualResponse(BaseModel):
    """
    Представление начисления преподавателю или менеджеру.

    Attributes:
        id: UUID начисления.
        recipient_id: UUID получателя начисления.
        recipient_type: Тип получателя (`teacher`/`manager`).
        branch_id: UUID филиала.
        source_type: Тип источника (`lesson`/`accepted_lead`/`first_payment`/`retention`/`adjustment`).
        source_id: UUID сущности-источника начисления.
        amount_minor: Сумма начисления в минорных единицах.
        currency: Код валюты ISO 4217.
        status: Статус начисления (`accrued`/`approved`/`paid`/`reversed`).
        payroll_period_id: UUID выплатного периода или `null`.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Начисления в закрытом периоде не изменяются; возврат сторнирует
        связанное начисление статусом `reversed`.

    Examples:
        >>> PayrollAccrualResponse.model_validate(accrual)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    recipient_id: UUID
    recipient_type: RecipientType
    branch_id: UUID
    source_type: AccrualSourceType
    source_id: UUID
    amount_minor: int
    currency: str
    status: AccrualStatus
    payroll_period_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PayrollPeriodResponse(BaseModel):
    """
    Представление выплатного периода филиала.

    Attributes:
        id: UUID периода.
        branch_id: UUID филиала.
        period: Период в формате `YYYY-MM`.
        status: Статус периода (`open`/`closed`/`paid`).
        closed_at: Время закрытия периода (UTC).
        closed_by: UUID пользователя, закрывшего период.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Период создаётся автоматически при начислении и закрывается директором
        или администратором.

    Examples:
        >>> PayrollPeriodResponse.model_validate(period)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    branch_id: UUID
    period: str
    status: PayrollPeriodStatus
    closed_at: datetime | None
    closed_by: UUID | None
    created_at: datetime
    updated_at: datetime


class PayrollExportRow(BaseModel):
    """
    Строка выгрузки ведомости периода.

    Attributes:
        accrual_id: UUID начисления.
        recipient_id: UUID получателя.
        recipient_type: Тип получателя.
        source_type: Тип источника начисления.
        source_id: UUID источника начисления.
        amount_minor: Сумма начисления в минорных единицах.
        currency: Код валюты ISO 4217.
        status: Статус начисления.
        created_at: Время создания начисления (UTC).

    Notes:
        Используется JSON-выгрузкой ведомости; CSV содержит те же поля.

    Examples:
        >>> PayrollExportRow(...)
    """

    accrual_id: UUID
    recipient_id: UUID
    recipient_type: RecipientType
    source_type: AccrualSourceType
    source_id: UUID
    amount_minor: int
    currency: str
    status: AccrualStatus
    created_at: datetime


__all__ = [
    "ManagerRuleCreateRequest",
    "ManagerRuleResponse",
    "PayrollAccrualResponse",
    "PayrollExportRow",
    "PayrollPeriodResponse",
    "TeacherRateCreateRequest",
    "TeacherRateResponse",
]
