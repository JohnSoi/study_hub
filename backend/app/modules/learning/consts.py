"""
Константы модуля learning: роли, ограничения и события учебного контента.
"""

from app.core import UserRole

from .types import MaterialType, QuestionType, QuizStatus, SubmissionStatus

LEARNING_READ_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
        UserRole.STUDENT,
    }
)
LEARNING_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)
LEARNING_SUBMISSION_ROLES: frozenset[UserRole] = frozenset({UserRole.STUDENT})
LEARNING_GRADE_ROLES: frozenset[UserRole] = frozenset(
    {
        UserRole.ADMIN,
        UserRole.DIRECTOR,
        UserRole.ACADEMIC_HEAD,
        UserRole.TEACHER,
    }
)

MATERIAL_TEXT_TYPE: str = MaterialType.TEXT.value
MATERIAL_LINK_TYPE: str = MaterialType.LINK.value
MATERIAL_FILE_TYPE: str = MaterialType.FILE.value
MATERIAL_JSON_TYPES: frozenset[str] = frozenset({MATERIAL_TEXT_TYPE, MATERIAL_LINK_TYPE})
MATERIAL_DOWNLOAD_FALLBACK_NAME: str = "material"

SUBMISSION_SUBMITTED_STATUS: str = SubmissionStatus.SUBMITTED.value
SUBMISSION_GRADED_STATUS: str = SubmissionStatus.GRADED.value

QUIZ_DRAFT_STATUS: str = QuizStatus.DRAFT.value
QUIZ_PUBLISHED_STATUS: str = QuizStatus.PUBLISHED.value
QUIZ_ARCHIVED_STATUS: str = QuizStatus.ARCHIVED.value

QUESTION_SINGLE_CHOICE: str = QuestionType.SINGLE_CHOICE.value
QUESTION_MULTIPLE_CHOICE: str = QuestionType.MULTIPLE_CHOICE.value
QUESTION_SHORT_TEXT: str = QuestionType.SHORT_TEXT.value

QUIZ_OPTION_MIN_COUNT: int = 2
QUIZ_DEFAULT_ATTEMPT_TTL_HOURS: int = 24
QUIZ_MAX_ANSWERS_BYTES: int = 65536

ASSIGNMENT_GRADED_EVENT_TYPE: str = "assignment.graded"
QUIZ_PUBLISHED_EVENT_TYPE: str = "quiz.published"
