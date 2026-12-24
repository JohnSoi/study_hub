"""
Перечисления модуля groups.
"""

from enum import StrEnum


class GroupStatus(StrEnum):
    """
    Статус учебной группы.

    Notes:
        Переходы статусов описаны в §7.1 спецификации.

    Examples:
        >>> GroupStatus.RECRUITING.value
        'recruiting'
    """

    DRAFT = "draft"
    RECRUITING = "recruiting"
    ACTIVE = "active"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class GroupStudentStatus(StrEnum):
    """
    Статус записи студента в группу.

    Notes:
        `transferred` используется при переводе в другой филиал или группу.

    Examples:
        >>> GroupStudentStatus.TRANSFERRED.value
        'transferred'
    """

    ACTIVE = "active"
    TRANSFERRED = "transferred"
    COMPLETED = "completed"
    DROPPED = "dropped"


class GuardianLinkStatus(StrEnum):
    """
    Статус связи «родитель/куратор — студент».

    Notes:
        Связь подтверждается студентом и отзывается любой стороной.

    Examples:
        >>> GuardianLinkStatus.ACTIVE.value
        'active'
    """

    PENDING = "pending"
    ACTIVE = "active"
    REVOKED = "revoked"
