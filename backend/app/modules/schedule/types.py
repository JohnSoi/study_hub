"""
Перечисления модуля schedule.
"""

from enum import StrEnum


class LessonStatus(StrEnum):
    """
    Статус занятия группы.

    Notes:
        Оплата преподавателя начисляется только за занятия в статусе `held`.

    Examples:
        >>> LessonStatus.HELD.value
        'held'
    """

    PLANNED = "planned"
    HELD = "held"
    CANCELLED_BY_SCHOOL = "cancelled_by_school"
    CANCELLED_BY_TEACHER = "cancelled_by_teacher"


class LessonChangeRequestStatus(StrEnum):
    """
    Статус запроса студента на перенос занятия.

    Notes:
        Решение принимает завуч группы; до решения занятие не меняется.

    Examples:
        >>> LessonChangeRequestStatus.PENDING.value
        'pending'
    """

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
