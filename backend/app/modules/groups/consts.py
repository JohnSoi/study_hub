"""
Константы модуля groups.
"""

import re

from app.core import UserRole

from .types import GroupStatus

LOCAL_TIME_PATTERN: re.Pattern[str] = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
GROUP_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.MANAGER,
    }
)
GROUP_MANAGEMENT_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
ENROLLMENT_MANAGEMENT_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
GROUP_ACADEMIC_HEAD_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
GUARDIAN_LINK_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.PARENT,
        UserRole.STUDENT,
    }
)
GUARDIAN_LINK_CREATE_ROLES: frozenset[UserRole] = frozenset({UserRole.PARENT})
GUARDIAN_LINK_CONFIRM_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})
GUARDIAN_LINK_REVOKE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.PARENT,
        UserRole.STUDENT,
    }
)
ALLOWED_STATUS_TRANSITIONS: dict[GroupStatus, frozenset[GroupStatus]] = {
    GroupStatus.DRAFT: frozenset({GroupStatus.RECRUITING, GroupStatus.CANCELLED}),
    GroupStatus.RECRUITING: frozenset({GroupStatus.ACTIVE, GroupStatus.CANCELLED}),
    GroupStatus.ACTIVE: frozenset({GroupStatus.FINISHED, GroupStatus.CANCELLED}),
    GroupStatus.FINISHED: frozenset(),
    GroupStatus.CANCELLED: frozenset(),
}
