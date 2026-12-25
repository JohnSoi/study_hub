"""
Константы модуля attendance: роли, события, лимиты и правила отработок.
"""

import re

from app.core import UserRole
from app.modules.schedule import LessonStatus

from .types import AttendanceStatus, MakeupStatus

CHARGED_ATTENDANCE_STATUSES: frozenset[AttendanceStatus] = frozenset(
    {
        AttendanceStatus.PRESENT,
        AttendanceStatus.LATE,
        AttendanceStatus.ABSENT,
    }
)

ATTENDANCE_MARK_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)
ATTENDANCE_CORRECTION_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
ATTENDANCE_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.STUDENT,
        UserRole.PARENT,
    }
)
MAKEUP_ACTOR_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.STUDENT,
        UserRole.PARENT,
        UserRole.ACADEMIC_HEAD,
    }
)
MAKEUP_QUEUE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.STUDENT,
        UserRole.PARENT,
    }
)

LESSON_ATTENDANCE_ALLOWED_STATUSES: frozenset[str] = frozenset(
    {
        LessonStatus.PLANNED.value,
        LessonStatus.HELD.value,
    }
)

MAKEUP_MISSED_ATTENDANCE_STATUSES: frozenset[str] = frozenset(
    {
        AttendanceStatus.ABSENT.value,
        AttendanceStatus.EXCUSED.value,
    }
)
MAKEUP_BOOKED_STATUS: str = MakeupStatus.BOOKED.value
MAKEUP_ATTENDED_STATUS: str = MakeupStatus.ATTENDED.value
MAKEUP_MISSED_STATUS: str = MakeupStatus.MISSED.value
MAKEUP_CANCELLED_STATUS: str = MakeupStatus.CANCELLED.value

ATTENDANCE_MARKED_EVENT_TYPE: str = "attendance.marked"
ATTENDANCE_CORRECTED_EVENT_TYPE: str = "attendance.corrected"
MAKEUP_BOOKED_EVENT_TYPE: str = "makeup.booked"
MAKEUP_CANCELLED_EVENT_TYPE: str = "makeup.cancelled"

IDEMPOTENCY_KEY_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
ATTENDANCE_IDEMPOTENCY_KEY_PREFIX: str = "idempotency:attendance:"
