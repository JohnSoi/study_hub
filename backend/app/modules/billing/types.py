"""
Перечисления модуля billing.
"""

from enum import StrEnum


class InvoiceStatus(StrEnum):
    """
    Статус счёта студента.

    Notes:
        Счёт становится `paid`, когда сумма платежей покрывает его сумму.

    Examples:
        >>> InvoiceStatus.UNPAID.value
        'unpaid'
    """

    UNPAID = "unpaid"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentMethod(StrEnum):
    """
    Способ фиксации платежа сотрудником.

    Notes:
        Онлайн-эквайринг в первой версии не используется.

    Examples:
        >>> PaymentMethod.CASH.value
        'cash'
    """

    CASH = "cash"
    CARD_TERMINAL = "card_terminal"
    BANK_TRANSFER = "bank_transfer"
    OTHER = "other"


class SubscriptionStatus(StrEnum):
    """
    Статус абонемента студента на курс.

    Notes:
        Баланс определяется журналом списаний `subscription_ledger`.

    Examples:
        >>> SubscriptionStatus.ACTIVE.value
        'active'
    """

    ACTIVE = "active"
    EXHAUSTED = "exhausted"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class LedgerEntryType(StrEnum):
    """
    Тип записи журнала списаний абонемента.

    Notes:
        Журнал append-only; исправления создают компенсирующие записи.

    Examples:
        >>> LedgerEntryType.ATTENDANCE_CHARGE.value
        'attendance_charge'
    """

    ATTENDANCE_CHARGE = "attendance_charge"
    REFUND = "refund"
    ADJUSTMENT = "adjustment"
    TRANSFER_OUT = "transfer_out"
