"""
Константы модуля feedback: роли, события и лимиты модерации.
"""

from app.core import UserRole
from app.modules.feedback.types import ModerationStatus

MODERATION_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
    }
)
REVIEW_LIST_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
        UserRole.STUDENT,
    }
)
REVIEW_CREATE_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})
TEACHER_RATING_STUDENT_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})
TEACHER_RATING_SUMMARY_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.STUDENT,
    }
)
TEACHER_RATING_UPDATE_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})

MODERATION_STATUS_PENDING: str = ModerationStatus.PENDING.value
MODERATION_STATUS_APPROVED: str = ModerationStatus.APPROVED.value
MODERATION_STATUS_REJECTED: str = ModerationStatus.REJECTED.value

REVIEW_MODERATED_EVENT_TYPE: str = "review.moderated"
TEACHER_RATING_MODERATED_EVENT_TYPE: str = "teacher_rating.moderated"
AUDIT_LOGGER_NAME: str = "studyhub.audit"
PUBLIC_AUTHOR_FALLBACK_NAME: str = "Студент"
MAX_REVIEW_TEXT_LENGTH: int = 5000
MAX_RATING_COMMENT_LENGTH: int = 2000
AVERAGE_ROUND_DIGITS: int = 2
