"""
Публичный API модуля analytics.
"""

from typing import TYPE_CHECKING, Any

from .branch_services import get_branch_analytics, get_overview_analytics
from .group_services import get_group_analytics
from .schemas import (
    AnalyticsPeriodInfo,
    AssignmentStats,
    AttendanceStats,
    BranchAnalyticsResponse,
    DebtStats,
    GroupAnalyticsResponse,
    LeadConversionStats,
    MakeupStats,
    OverviewAnalyticsResponse,
    PlanProgressStats,
    QuizStats,
    RevenueStats,
    StudentAnalyticsResponse,
    StudentEnrollmentItem,
    StudentRatingStats,
    SubmissionStats,
    TeacherAccrualSummary,
    TeacherAnalyticsResponse,
)
from .student_services import get_student_analytics
from .teacher_services import get_teacher_analytics

if TYPE_CHECKING:
    from fastapi import APIRouter

    analytics_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте сервисов."""

    if name == "analytics_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "AnalyticsPeriodInfo",
    "AssignmentStats",
    "AttendanceStats",
    "BranchAnalyticsResponse",
    "DebtStats",
    "GroupAnalyticsResponse",
    "LeadConversionStats",
    "MakeupStats",
    "OverviewAnalyticsResponse",
    "PlanProgressStats",
    "QuizStats",
    "RevenueStats",
    "StudentAnalyticsResponse",
    "StudentEnrollmentItem",
    "StudentRatingStats",
    "SubmissionStats",
    "TeacherAccrualSummary",
    "TeacherAnalyticsResponse",
    "analytics_router",
    "get_branch_analytics",
    "get_group_analytics",
    "get_overview_analytics",
    "get_student_analytics",
    "get_teacher_analytics",
]
