"""
Публичный API модуля schedule.
"""

from typing import TYPE_CHECKING, Any

from .models import Lesson, LessonChangeRequest, LessonReschedule
from .services import (
    ensure_group_lessons_generated,
    ensure_group_manage_access,
    ensure_group_teaching_access,
    get_lesson_or_404,
    get_visible_lesson,
    group_has_held_lessons,
    process_missing_meeting_links,
)
from .types import LessonChangeRequestStatus, LessonStatus
from .worker import run_meeting_link_worker

if TYPE_CHECKING:
    from fastapi import APIRouter

    schedule_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "schedule_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Lesson",
    "LessonChangeRequest",
    "LessonChangeRequestStatus",
    "LessonReschedule",
    "LessonStatus",
    "ensure_group_lessons_generated",
    "ensure_group_manage_access",
    "ensure_group_teaching_access",
    "get_lesson_or_404",
    "get_visible_lesson",
    "group_has_held_lessons",
    "process_missing_meeting_links",
    "run_meeting_link_worker",
    "schedule_router",
]
