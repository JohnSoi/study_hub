"""
Константы модуля organization.
"""

import re

from app.core import UserRole

BRANCH_CLOSING_BLOCKED_EVENT_TYPE: str = "branch.closing_blocked"
FEATURE_KEY_PATTERN: re.Pattern[str] = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
CURRENCY_PATTERN: re.Pattern[str] = re.compile(r"^[A-Z]{3}$")
STAFF_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.MANAGER,
    }
)
BRANCH_MANAGEMENT_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
UPDATABLE_BRANCH_FIELDS: frozenset[str] = frozenset(
    {
        "name",
        "city",
        "address",
        "phone",
        "email",
        "timezone",
        "currency",
        "is_online",
        "is_public",
    }
)
DIRECTOR_CREATABLE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.MANAGER,
    }
)
