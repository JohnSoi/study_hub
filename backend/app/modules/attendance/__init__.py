"""
Публичный API модуля attendance.
"""

from typing import TYPE_CHECKING, Any

from .consts import CHARGED_ATTENDANCE_STATUSES
from .models import Attendance, MakeupBooking
from .schemas import (
    AttendanceBulkUpsertRequest,
    AttendanceCorrectRequest,
    AttendanceMarkInput,
    AttendanceResponse,
    MakeupAvailableSlotResponse,
    MakeupCreateRequest,
    MakeupResponse,
)
from .services import (
    cancel_makeup_booking,
    correct_attendance,
    create_makeup_booking,
    list_lesson_attendance,
    list_makeup_available_slots,
    list_makeups,
    upsert_lesson_attendance,
)
from .types import AttendanceStatus, MakeupStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    attendance_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "attendance_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Attendance",
    "AttendanceBulkUpsertRequest",
    "AttendanceCorrectRequest",
    "AttendanceMarkInput",
    "AttendanceResponse",
    "AttendanceStatus",
    "CHARGED_ATTENDANCE_STATUSES",
    "MakeupAvailableSlotResponse",
    "MakeupBooking",
    "MakeupCreateRequest",
    "MakeupResponse",
    "MakeupStatus",
    "attendance_router",
    "cancel_makeup_booking",
    "correct_attendance",
    "create_makeup_booking",
    "list_lesson_attendance",
    "list_makeup_available_slots",
    "list_makeups",
    "upsert_lesson_attendance",
]
