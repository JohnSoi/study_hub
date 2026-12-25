"""
Константы модуля crm: роли, события и правила лидов.
"""

from app.core import UserRole

from .types import LeadStatus

LEAD_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
    }
)
LEAD_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
    }
)
LEAD_ASSIGN_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})
LEAD_ACCEPT_ROLES: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.DIRECTOR})

LEAD_STATUS_NEW: str = LeadStatus.NEW.value
LEAD_STATUS_ACCEPTED: str = LeadStatus.ACCEPTED.value
LEAD_STATUS_REJECTED: str = LeadStatus.REJECTED.value
LEAD_STATUS_LOST: str = LeadStatus.LOST.value
LEAD_STATUS_CONTACTED: str = LeadStatus.CONTACTED.value
LEAD_STATUS_TRIAL: str = LeadStatus.TRIAL.value
LEAD_DECISION_STATUSES: frozenset[str] = frozenset({LEAD_STATUS_ACCEPTED, LEAD_STATUS_REJECTED})
LEAD_CLOSED_STATUSES: frozenset[str] = frozenset({LEAD_STATUS_REJECTED, LEAD_STATUS_LOST})
LEAD_ANONYMIZED_NAME: str = "Анонимный лид"
LEAD_DEFAULT_DUE_DAYS: int = 7

LEAD_CREATED_EVENT_TYPE: str = "lead.created"
LEAD_ASSIGNED_EVENT_TYPE: str = "lead.assigned"
LEAD_STATUS_CHANGED_EVENT_TYPE: str = "lead.status_changed"
