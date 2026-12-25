"""
Публичный API модуля compensation.
"""

from typing import TYPE_CHECKING, Any

from .accrual_services import (
    accrue_manager_accepted_lead,
    accrue_manager_first_payment,
    accrue_teacher_lesson,
    process_retention_bonuses,
    reverse_first_payment_accruals,
)
from .models import ManagerRule, PayrollAccrual, PayrollPeriod, TeacherRate
from .schemas import (
    ManagerRuleCreateRequest,
    ManagerRuleResponse,
    PayrollAccrualResponse,
    PayrollExportRow,
    PayrollPeriodResponse,
    TeacherRateCreateRequest,
    TeacherRateResponse,
)
from .types import AccrualSourceType, AccrualStatus, PayrollPeriodStatus, RecipientType

if TYPE_CHECKING:
    from fastapi import APIRouter

    compensation_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "compensation_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "AccrualSourceType",
    "AccrualStatus",
    "ManagerRule",
    "ManagerRuleCreateRequest",
    "ManagerRuleResponse",
    "PayrollAccrual",
    "PayrollAccrualResponse",
    "PayrollExportRow",
    "PayrollPeriod",
    "PayrollPeriodResponse",
    "PayrollPeriodStatus",
    "RecipientType",
    "TeacherRate",
    "TeacherRateCreateRequest",
    "TeacherRateResponse",
    "accrue_manager_accepted_lead",
    "accrue_manager_first_payment",
    "accrue_teacher_lesson",
    "compensation_router",
    "process_retention_bonuses",
    "reverse_first_payment_accruals",
]
