"""
Публичный API модуля groups.
"""

from typing import TYPE_CHECKING, Any

from .guardian_services import (
    confirm_guardian_link,
    create_guardian_link,
    list_guardian_links,
    revoke_guardian_link,
)
from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher, GuardianLink
from .schemas import (
    AcademicHeadUpdateRequest,
    ActiveGroupRef,
    ActiveTeacherRef,
    GroupCreateRequest,
    GroupEnrollRequest,
    GroupResponse,
    GroupScheduleSlotInput,
    GroupScheduleSlotResponse,
    GroupScheduleSlotsReplaceRequest,
    GroupStatusChangeRequest,
    GroupStudentResponse,
    GroupTeacherAssignRequest,
    GroupTeacherResponse,
    GroupTransferRequest,
    GroupUpdateRequest,
    GuardianLinkCreateRequest,
    GuardianLinkResponse,
    PublicGroupTeacherRef,
    PublicRecruitingGroupRef,
    PublicScheduleSlotRef,
    RateCoefficientUpdateRequest,
)
from .services import (
    assign_group_teacher,
    build_group_response,
    build_schedule_slot_response,
    change_group_status,
    count_active_group_students,
    create_group,
    drop_student_from_group,
    enroll_student_in_group,
    ensure_group_can_be_public,
    ensure_group_capacity,
    ensure_student_enrollment_rules,
    ensure_student_transfer_rules,
    get_active_enrollment,
    get_active_group_refs,
    get_active_group_teachers,
    get_active_teacher_refs,
    get_group_or_404,
    get_group_schedule_slots,
    get_manageable_group,
    get_public_course_teacher_ids,
    get_student_for_enrollment,
    get_visible_group,
    group_teacher_is_active,
    list_group_students,
    list_groups_for_actor,
    list_public_group_teacher_refs,
    list_public_recruiting_groups,
    replace_schedule_slots,
    set_group_academic_head,
    transfer_student_between_groups,
    unassign_group_teacher,
    update_group,
    update_group_rate_coefficient,
)
from .types import GroupStatus, GroupStudentStatus, GuardianLinkStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    groups_router: APIRouter
    guardians_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутеры, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "groups_router":
        from .api import router

        return router

    if name == "guardians_router":
        from .guardian_api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "AcademicHeadUpdateRequest",
    "ActiveGroupRef",
    "ActiveTeacherRef",
    "Group",
    "GroupCreateRequest",
    "GroupEnrollRequest",
    "GroupResponse",
    "GroupScheduleSlot",
    "GroupScheduleSlotInput",
    "GroupScheduleSlotResponse",
    "GroupScheduleSlotsReplaceRequest",
    "GroupStatus",
    "GroupStatusChangeRequest",
    "GroupStudent",
    "GroupStudentResponse",
    "GroupStudentStatus",
    "GroupTeacher",
    "GroupTeacherAssignRequest",
    "GroupTeacherResponse",
    "GroupTransferRequest",
    "GroupUpdateRequest",
    "GuardianLink",
    "GuardianLinkCreateRequest",
    "GuardianLinkResponse",
    "GuardianLinkStatus",
    "PublicGroupTeacherRef",
    "PublicRecruitingGroupRef",
    "PublicScheduleSlotRef",
    "RateCoefficientUpdateRequest",
    "assign_group_teacher",
    "build_group_response",
    "build_schedule_slot_response",
    "change_group_status",
    "confirm_guardian_link",
    "count_active_group_students",
    "create_group",
    "create_guardian_link",
    "drop_student_from_group",
    "enroll_student_in_group",
    "ensure_group_can_be_public",
    "ensure_group_capacity",
    "ensure_student_enrollment_rules",
    "ensure_student_transfer_rules",
    "get_active_enrollment",
    "get_active_group_refs",
    "get_active_group_teachers",
    "get_active_teacher_refs",
    "get_group_or_404",
    "get_group_schedule_slots",
    "get_manageable_group",
    "get_public_course_teacher_ids",
    "get_student_for_enrollment",
    "get_visible_group",
    "group_teacher_is_active",
    "groups_router",
    "guardians_router",
    "list_group_students",
    "list_groups_for_actor",
    "list_guardian_links",
    "list_public_group_teacher_refs",
    "list_public_recruiting_groups",
    "replace_schedule_slots",
    "revoke_guardian_link",
    "set_group_academic_head",
    "transfer_student_between_groups",
    "unassign_group_teacher",
    "update_group",
    "update_group_rate_coefficient",
]
