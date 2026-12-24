"""
Константы модуля attendance.
"""

from .types import AttendanceStatus

CHARGED_ATTENDANCE_STATUSES: frozenset[AttendanceStatus] = frozenset(
    {
        AttendanceStatus.PRESENT,
        AttendanceStatus.LATE,
        AttendanceStatus.ABSENT,
    }
)
