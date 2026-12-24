"""
Публичный API модуля groups.
"""

from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher, GuardianLink
from .schemas import (
    ActiveGroupRef,
    ActiveTeacherRef,
    PublicGroupTeacherRef,
    PublicRecruitingGroupRef,
    PublicScheduleSlotRef,
)
from .services import (
    get_active_group_refs,
    get_active_teacher_refs,
    get_public_course_teacher_ids,
    list_public_group_teacher_refs,
    list_public_recruiting_groups,
)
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
    "PublicGroupTeacherRef",
    "PublicRecruitingGroupRef",
    "PublicScheduleSlotRef",
    "get_active_group_refs",
    "get_active_teacher_refs",
    "get_public_course_teacher_ids",
    "list_public_group_teacher_refs",
    "list_public_recruiting_groups",
]
