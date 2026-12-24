"""
Перечисления модуля compensation.
"""

from enum import StrEnum


class RecipientType(StrEnum):
    """
    Тип получателя начисления.

    Notes:
        Преподаватели получают начисления за проведённые занятия,
        менеджеры — по комбинированному правилу.

    Examples:
        >>> RecipientType.TEACHER.value
        'teacher'
    """

    TEACHER = "teacher"
    MANAGER = "manager"


class AccrualSourceType(StrEnum):
    """
    Источник начисления.

    Notes:
        Исправления оформляются отдельными записями с типом `adjustment`.

    Examples:
        >>> AccrualSourceType.FIRST_PAYMENT.value
        'first_payment'
    """

    LESSON = "lesson"
    ACCEPTED_LEAD = "accepted_lead"
    FIRST_PAYMENT = "first_payment"
    RETENTION = "retention"
    ADJUSTMENT = "adjustment"


class AccrualStatus(StrEnum):
    """
    Статус начисления.

    Notes:
        Возврат платежа сторнирует связанное начисление статусом `reversed`.

    Examples:
        >>> AccrualStatus.ACCRUED.value
        'accrued'
    """

    ACCRUED = "accrued"
    APPROVED = "approved"
    PAID = "paid"
    REVERSED = "reversed"


class PayrollPeriodStatus(StrEnum):
    """
    Статус выплатного периода филиала.

    Notes:
        После закрытия периода начисления в нём не изменяются.

    Examples:
        >>> PayrollPeriodStatus.OPEN.value
        'open'
    """

    OPEN = "open"
    CLOSED = "closed"
    PAID = "paid"
