"""
Константы модуля billing: роли, события, статусы и шаблоны ключей.
"""

import re

from app.core import UserRole

FINANCE_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
FINANCE_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
        UserRole.STUDENT,
        UserRole.PARENT,
    }
)
DEBT_REPORT_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})

INVOICE_UNPAID_STATUS: str = "unpaid"
INVOICE_PAID_STATUS: str = "paid"
INVOICE_CANCELLED_STATUS: str = "cancelled"
INVOICE_REFUNDED_STATUS: str = "refunded"

SUBSCRIPTION_ACTIVE_STATUS: str = "active"
SUBSCRIPTION_EXHAUSTED_STATUS: str = "exhausted"
SUBSCRIPTION_EXPIRED_STATUS: str = "expired"
SUBSCRIPTION_CANCELLED_STATUS: str = "cancelled"

LEDGER_ATTENDANCE_CHARGE: str = "attendance_charge"
LEDGER_REFUND: str = "refund"
LEDGER_ADJUSTMENT: str = "adjustment"

INVOICE_ISSUED_EVENT_TYPE: str = "invoice.issued"
PAYMENT_RECEIVED_EVENT_TYPE: str = "payment.received"
SUBSCRIPTION_LOW_EVENT_TYPE: str = "subscription.low"
SUBSCRIPTION_EXHAUSTED_EVENT_TYPE: str = "subscription.exhausted"

LOW_LESSONS_THRESHOLD: int = 2
DEBT_ON_UNCHARGED_ATTENDANCE_FEATURE_KEY: str = "debt_on_uncharged_attendance"
UNCHARGED_DEBT_ATTENDANCE_STATUSES: tuple[str, ...] = ("present", "late", "absent")

ATTENDANCE_REFERENCE_PREFIX: str = "attendance:"
PAYMENT_IDEMPOTENCY_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9._:-]{1,80}$")
PAYMENT_IDEMPOTENCY_PREFIX: str = "payment:"
