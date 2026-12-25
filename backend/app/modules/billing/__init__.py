"""
Публичный API модуля billing.
"""

from typing import TYPE_CHECKING, Any

from .debt_services import get_debts_report
from .invoice_services import cancel_invoice, create_invoice, list_invoices, record_invoice_payment
from .models import Invoice, Payment, Subscription, SubscriptionLedger
from .schemas import (
    BranchDebtResponse,
    InvoiceCreateRequest,
    InvoiceResponse,
    LedgerEntryResponse,
    PaymentCreateRequest,
    PaymentResponse,
    SubscriptionAdjustRequest,
    SubscriptionResponse,
)
from .subscription_services import (
    adjust_subscription,
    charge_attendance_if_possible,
    compensate_attendance_charge,
    list_student_ledger,
    list_student_subscriptions,
)
from .types import InvoiceStatus, LedgerEntryType, PaymentMethod, SubscriptionStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    billing_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "billing_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "BranchDebtResponse",
    "Invoice",
    "InvoiceCreateRequest",
    "InvoiceResponse",
    "InvoiceStatus",
    "LedgerEntryResponse",
    "LedgerEntryType",
    "Payment",
    "PaymentCreateRequest",
    "PaymentMethod",
    "PaymentResponse",
    "Subscription",
    "SubscriptionAdjustRequest",
    "SubscriptionLedger",
    "SubscriptionResponse",
    "SubscriptionStatus",
    "adjust_subscription",
    "billing_router",
    "cancel_invoice",
    "charge_attendance_if_possible",
    "compensate_attendance_charge",
    "create_invoice",
    "get_debts_report",
    "list_invoices",
    "list_student_ledger",
    "list_student_subscriptions",
    "record_invoice_payment",
]
