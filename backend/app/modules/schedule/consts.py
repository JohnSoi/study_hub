"""
Константы модуля schedule: роли, события уведомлений и лимиты генерации.
"""

from app.core import UserRole

from .types import LessonStatus

LESSON_PLANNED_STATUS: str = LessonStatus.PLANNED.value
LESSON_HELD_STATUS: str = LessonStatus.HELD.value
LESSON_CANCELLED_BY_SCHOOL_STATUS: str = LessonStatus.CANCELLED_BY_SCHOOL.value
ACTIVE_LESSON_STATUSES: tuple[str, ...] = (
    LessonStatus.PLANNED.value,
    LessonStatus.HELD.value,
)

LESSON_STAFF_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.MANAGER,
    }
)
LESSON_MANAGEMENT_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
LESSON_TEACHING_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)
LESSON_CHANGE_DECISION_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
    }
)
CALENDAR_BRANCH_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.MANAGER,
    }
)
LESSON_CHANGE_REQUEST_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})

LESSON_RESCHEDULED_EVENT_TYPE: str = "lesson.rescheduled"
LESSON_CANCELLED_EVENT_TYPE: str = "lesson.cancelled"
LESSON_MEETING_LINK_PUBLISHED_EVENT_TYPE: str = "lesson.meeting_link_published"
LESSON_MEETING_LINK_MISSING_EVENT_TYPE: str = "lesson.meeting_link_missing"

MAX_GENERATION_SEARCH_DAYS: int = 366 * 5
CALENDAR_FEED_TOKEN_BYTES: int = 32
CALENDAR_FEED_UID_DOMAIN: str = "studyhub"
CALENDAR_FEED_FILENAME: str = "studyhub-calendar.ics"
CALENDAR_DEFAULT_TIMEZONE: str = "UTC"
CALENDAR_FEED_HISTORY_START: int = 1970
CALENDAR_FEED_HISTORY_END: int = 2100
