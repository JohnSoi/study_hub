"""
Схемы данных модуля billing: счета, платежи, абонементы, журнал и долги.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .types import InvoiceStatus, LedgerEntryType, PaymentMethod, SubscriptionStatus


class InvoiceCreateRequest(BaseModel):
    """
    Тело запроса выставления счёта студенту.

    Attributes:
        student_id: UUID студента.
        subscription_plan_id: UUID тарифа курса в филиале.
        due_at: Срок оплаты счёта (UTC или с часовым поясом).

    Notes:
        Сумма, валюта и филиал берутся из тарифа и фиксируются в счёте.

    Examples:
        >>> InvoiceCreateRequest(student_id=student_id, subscription_plan_id=plan_id, due_at="2027-02-01T12:00:00Z")
    """

    model_config = ConfigDict(extra="forbid")

    student_id: UUID
    subscription_plan_id: UUID
    due_at: datetime


class InvoiceResponse(BaseModel):
    """
    Представление счёта студенту.

    Attributes:
        id: UUID счёта.
        student_id: UUID студента.
        subscription_plan_id: UUID тарифа.
        branch_id: UUID филиала.
        amount_minor: Сумма счёта в минорных единицах валюты.
        currency: Код валюты ISO 4217.
        status: Статус счёта (`unpaid`/`paid`/`cancelled`/`refunded`).
        paid_amount_minor: Суммарно внесённая положительная сумма платежей.
        due_at: Срок оплаты счёта (UTC).
        issued_at: Время выставления счёта (UTC).
        paid_at: Время полной оплаты счёта (UTC).
        created_by: UUID пользователя, создавшего счёт.
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Сумма и валюта счёта не меняются при последующем изменении тарифа.

    Examples:
        >>> InvoiceResponse(...)
    """

    id: UUID
    student_id: UUID
    subscription_plan_id: UUID
    branch_id: UUID
    amount_minor: int
    currency: str
    status: InvoiceStatus
    paid_amount_minor: int
    due_at: datetime
    issued_at: datetime
    paid_at: datetime | None
    created_by: UUID | None
    created_at: datetime
    updated_at: datetime


class PaymentCreateRequest(BaseModel):
    """
    Тело запроса фиксации платежа по счёту.

    Attributes:
        amount_minor: Сумма платежа в минорных единицах; для возврата — отрицательная.
        method: Способ платежа (`cash`/`card_terminal`/`bank_transfer`/`other`).
        paid_at: Необязательное время оплаты (по умолчанию текущее).

    Notes:
        Частичная оплата допустима; счёт становится `paid`, когда сумма платежей
        покрывает сумму счёта. Отрицательный платёж оформляет полный возврат
        оплаченного счёта.

    Examples:
        >>> PaymentCreateRequest(amount_minor=500000, method="card_terminal")
    """

    model_config = ConfigDict(extra="forbid")

    amount_minor: int
    method: PaymentMethod
    paid_at: datetime | None = None

    @field_validator("amount_minor")
    @classmethod
    def validate_amount_non_zero(cls, value: int) -> int:
        """
        Проверяет, что сумма платежа не равна нулю.

        Args:
            value: Сумма платежа в минорных единицах.

        Returns:
            int: Проверенная ненулевая сумма.

        Raises:
            ValueError: Если сумма равна нулю.

        Notes:
            Ноль отклоняется CHECK-ограничением БД и валидацией схемы.

        Examples:
            >>> PaymentCreateRequest.validate_amount_non_zero(100)
            100
        """

        if value == 0:
            raise ValueError("Сумма платежа не может быть нулевой.")

        return value


class PaymentResponse(BaseModel):
    """
    Представление записанного платежа.

    Attributes:
        id: UUID платежа.
        invoice_id: UUID счёта.
        amount_minor: Сумма платежа в минорных единицах (отрицательная для возврата).
        currency: Код валюты ISO 4217.
        method: Способ платежа.
        paid_at: Время оплаты (UTC).
        recorded_by: UUID сотрудника, зафиксировавшего платёж.
        invoice_status: Текущий статус счёта после платежа.
        created_at: Время создания записи (UTC).

    Notes:
        Служебный ключ идемпотентности наружу не отдаётся.

    Examples:
        >>> PaymentResponse(...)
    """

    id: UUID
    invoice_id: UUID
    amount_minor: int
    currency: str
    method: PaymentMethod
    paid_at: datetime
    recorded_by: UUID | None
    invoice_status: InvoiceStatus
    created_at: datetime


class SubscriptionResponse(BaseModel):
    """
    Представление абонемента студента на курс.

    Attributes:
        id: UUID абонемента.
        student_id: UUID студента.
        course_id: UUID курса.
        lessons_total: Общее количество занятий в абонементе.
        lessons_used: Использованное количество занятий.
        lessons_remaining: Остаток занятий.
        valid_until: Срок действия абонемента (UTC) или `null`.
        status: Статус абонемента (`active`/`exhausted`/`expired`/`cancelled`).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Абонемент привязан к студенту и курсу и переживает перевод между филиалами.

    Examples:
        >>> SubscriptionResponse(...)
    """

    id: UUID
    student_id: UUID
    course_id: UUID
    lessons_total: int
    lessons_used: int
    lessons_remaining: int
    valid_until: datetime | None
    status: SubscriptionStatus
    created_at: datetime
    updated_at: datetime


class SubscriptionAdjustRequest(BaseModel):
    """
    Тело запроса ручной корректировки абонемента.

    Attributes:
        lessons_delta: Изменение использованных занятий (положительное — списание,
            отрицательное — возврат занятий в баланс).
        reason: Необязательная причина/ссылка на документ для журнала.

    Notes:
        Итоговое значение `lessons_used` должно оставаться в диапазоне
        `0..lessons_total`; для `lessons_delta = 0` возвращается ошибка валидации.

    Examples:
        >>> SubscriptionAdjustRequest(lessons_delta=-1, reason="Компенсация")
    """

    model_config = ConfigDict(extra="forbid")

    lessons_delta: int
    reason: str | None = Field(default=None, max_length=255)

    @field_validator("lessons_delta")
    @classmethod
    def validate_delta_non_zero(cls, value: int) -> int:
        """
        Проверяет, что изменение баланса не равно нулю.

        Args:
            value: Изменение использованных занятий.

        Returns:
            int: Проверенное ненулевое изменение.

        Raises:
            ValueError: Если изменение равно нулю.

        Notes:
            Нулевое изменение не создаёт запись журнала и отклоняется.

        Examples:
            >>> SubscriptionAdjustRequest.validate_delta_non_zero(-1)
            -1
        """

        if value == 0:
            raise ValueError("Изменение баланса не может быть нулевым.")

        return value


class LedgerEntryResponse(BaseModel):
    """
    Представление записи append-only журнала списаний абонемента.

    Attributes:
        id: UUID записи журнала.
        subscription_id: UUID абонемента.
        type: Тип записи (`attendance_charge`/`refund`/`adjustment`/`transfer_out`).
        lessons_delta: Изменение использованных занятий (положительное — списание).
        reference: Ссылка на связанную сущность (например, `attendance:{uuid}`).
        created_by: UUID пользователя, создавшего запись.
        created_at: Время создания записи (UTC).

    Notes:
        Журнал не изменяется и не удаляется; исправления создают компенсирующие записи.

    Examples:
        >>> LedgerEntryResponse.model_validate(entry)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    subscription_id: UUID
    type: LedgerEntryType
    lessons_delta: int
    reference: str | None
    created_by: UUID | None
    created_at: datetime


class BranchDebtResponse(BaseModel):
    """
    Сводка по долгам филиала.

    Attributes:
        branch_id: UUID филиала.
        branch_name: Название филиала.
        overdue_invoices_count: Количество просроченных неоплаченных счетов.
        overdue_amount_minor: Сумма просроченных неоплаченных счетов.
        uncharged_attendances_count: Количество посещений без списания с абонемента
            (учитывается только при включённом флаге филиала).
        debt_on_uncharged_attendance_enabled: Признак правила «посещение без оплаты
            создаёт долг».
        currency: Код валюты филиала.

    Notes:
        Долг — неоплаченный счёт с истёкшим `due_at` и (при включённом правиле)
        посещения с `charged = false`.

    Examples:
        >>> BranchDebtResponse(...)
    """

    branch_id: UUID
    branch_name: str
    overdue_invoices_count: int
    overdue_amount_minor: int
    uncharged_attendances_count: int
    debt_on_uncharged_attendance_enabled: bool
    currency: str


__all__ = [
    "BranchDebtResponse",
    "InvoiceCreateRequest",
    "InvoiceResponse",
    "LedgerEntryResponse",
    "PaymentCreateRequest",
    "PaymentResponse",
    "SubscriptionAdjustRequest",
    "SubscriptionResponse",
]
