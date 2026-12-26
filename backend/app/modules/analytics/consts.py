"""
Константы модуля analytics: роли, границы периодов и точность расчётов.
"""

from datetime import date
from decimal import Decimal

from app.core import UserRole

ANALYTICS_BRANCH_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
ANALYTICS_OVERVIEW_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
ANALYTICS_GROUP_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)
ANALYTICS_STUDENT_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.STUDENT,
        UserRole.PARENT,
    }
)
ANALYTICS_TEACHER_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)

MIN_ANALYTICS_DATE: date = date(1970, 1, 1)
PERCENT_QUANT: Decimal = Decimal("0.01")
HOURS_QUANT: Decimal = Decimal("0.01")
SECONDS_IN_HOUR: Decimal = Decimal("3600")
DEFAULT_TIMEZONE: str = "UTC"
INVALID_QUERY_CODE: str = "invalid_query"
INVALID_QUERY_MESSAGE: str = "Некорректные параметры отчёта."
HUNDRED: Decimal = Decimal("100")
