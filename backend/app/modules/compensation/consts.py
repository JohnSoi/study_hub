"""
Константы модуля compensation: роли, периоды и статусы.
"""

import re

from app.core import UserRole

RATE_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.TEACHER,
    }
)
RATE_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN})
MANAGER_RULE_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
    }
)
MANAGER_RULE_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN})
ACCRUAL_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
        UserRole.TEACHER,
    }
)
PAYROLL_MANAGE_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})

PAYROLL_PERIOD_OPEN_STATUS: str = "open"
PAYROLL_PERIOD_CLOSED_STATUS: str = "closed"
PAYROLL_PERIOD_PAID_STATUS: str = "paid"

ACCRUAL_STATUS_ACCRUED: str = "accrued"
ACCRUAL_STATUS_APPROVED: str = "approved"
ACCRUAL_STATUS_REVERSED: str = "reversed"

PERIOD_PATTERN: re.Pattern[str] = re.compile(r"^[0-9]{4}-(0[1-9]|1[0-2])$")
EXPORT_FORMAT_JSON: str = "json"
EXPORT_FORMAT_CSV: str = "csv"
CSV_EXPORT_MEDIA_TYPE: str = "text/csv"
CSV_EXPORT_FILENAME: str = "payroll-period.csv"
