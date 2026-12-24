"""
Публичный API модуля groups.
"""

from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher, GuardianLink
from .schemas import ActiveGroupRef, ActiveTeacherRef
from .services import get_active_group_refs, get_active_teacher_refs
from .types import GroupStatus, GroupStudentStatus, GuardianLinkStatus

__all__ = [
    "ActiveGroupRef",
    "ActiveTeacherRef",
    "Group",
    "GroupScheduleSlot",
    "GroupStatus",
    "GroupStudent",
    "GroupStudentStatus",
    "GroupTeacher",
    "GuardianLink",
    "GuardianLinkStatus",
    "get_active_group_refs",
    "get_active_teacher_refs",
]
