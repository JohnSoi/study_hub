"""
Константы модуля catalog.
"""

import re

from app.core import UserRole

TIME_PATTERN: re.Pattern[str] = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
COURSE_STAFF_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.MANAGER,
    }
)
COURSE_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
COURSE_OWNER_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.DIRECTOR, UserRole.ACADEMIC_HEAD})
TEACHER_PUBLISH_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
TARIFF_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
