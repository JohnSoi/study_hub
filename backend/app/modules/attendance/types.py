"""
Перечисления модуля attendance.
"""

from enum import StrEnum


class AttendanceStatus(StrEnum):
    """
    Статус посещаемости студента на занятии.

    Notes:
        `present`, `late` и `absent` списывают занятие с абонемента;
        `excused` и `makeup_attended` не списывают.

    Examples:
        >>> AttendanceStatus.EXCUSED.value
        'excused'
    """

    PRESENT = "present"
    LATE = "late"
    ABSENT = "absent"
    EXCUSED = "excused"
    MAKEUP_ATTENDED = "makeup_attended"


class MakeupStatus(StrEnum):
    """
    Статус записи на отработку пропущенного занятия.

    Notes:
        Отмена возможна не позднее `MAKEUP_CANCEL_HOURS` до занятия.

    Examples:
        >>> MakeupStatus.BOOKED.value
        'booked'
    """

    BOOKED = "booked"
    ATTENDED = "attended"
    MISSED = "missed"
    CANCELLED = "cancelled"
