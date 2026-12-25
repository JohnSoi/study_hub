"""
Публичный API модуля feedback.
"""

from typing import TYPE_CHECKING, Any

from .models import Review, TeacherRating
from .rating_services import (
    get_own_teacher_rating,
    get_teacher_rating_summary,
    moderate_teacher_rating,
    upsert_teacher_rating,
)
from .review_services import (
    create_course_review,
    list_approved_public_reviews,
    list_course_reviews,
    moderate_review,
)
from .schemas import (
    ModerationDecisionRequest,
    ModerationQueueResponse,
    ModerationQueueReview,
    ModerationQueueTeacherRating,
    ReviewCreateRequest,
    ReviewResponse,
    TeacherRatingResponse,
    TeacherRatingSummaryResponse,
    TeacherRatingUpsertRequest,
)
from .types import ModerationDecision, ModerationStatus
from .utils import public_review_author_name

if TYPE_CHECKING:
    from fastapi import APIRouter

    feedback_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "feedback_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "ModerationDecision",
    "ModerationDecisionRequest",
    "ModerationQueueResponse",
    "ModerationQueueReview",
    "ModerationQueueTeacherRating",
    "ModerationStatus",
    "Review",
    "ReviewCreateRequest",
    "ReviewResponse",
    "TeacherRating",
    "TeacherRatingResponse",
    "TeacherRatingSummaryResponse",
    "TeacherRatingUpsertRequest",
    "create_course_review",
    "feedback_router",
    "get_own_teacher_rating",
    "get_teacher_rating_summary",
    "list_approved_public_reviews",
    "list_course_reviews",
    "moderate_review",
    "moderate_teacher_rating",
    "public_review_author_name",
    "upsert_teacher_rating",
]
