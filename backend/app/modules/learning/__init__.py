"""
Публичный API модуля learning.
"""

from typing import TYPE_CHECKING, Any

from .models import (
    Assignment,
    CourseModule,
    Material,
    Quiz,
    QuizAttempt,
    QuizQuestion,
    Submission,
)
from .schemas import (
    AssignmentCreateRequest,
    AssignmentResponse,
    CourseModuleCreateRequest,
    CourseModuleResponse,
    MaterialCreateRequest,
    MaterialResponse,
    QuizAttemptResultResponse,
    QuizAttemptStartResponse,
    QuizAttemptSubmitRequest,
    QuizCreateRequest,
    QuizDetailResponse,
    QuizQuestionInput,
    QuizQuestionResponse,
    QuizResponse,
    QuizStudentQuestionResponse,
    QuizUpdateRequest,
    SubmissionGradeRequest,
    SubmissionResponse,
)
from .types import (
    MaterialType,
    QuestionType,
    QuizAttemptStatus,
    QuizStatus,
    SubmissionStatus,
)

if TYPE_CHECKING:
    from fastapi import APIRouter

    learning_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "learning_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Assignment",
    "AssignmentCreateRequest",
    "AssignmentResponse",
    "CourseModule",
    "CourseModuleCreateRequest",
    "CourseModuleResponse",
    "Material",
    "MaterialCreateRequest",
    "MaterialResponse",
    "MaterialType",
    "QuestionType",
    "Quiz",
    "QuizAttempt",
    "QuizAttemptResultResponse",
    "QuizAttemptStartResponse",
    "QuizAttemptStatus",
    "QuizAttemptSubmitRequest",
    "QuizCreateRequest",
    "QuizDetailResponse",
    "QuizQuestion",
    "QuizQuestionInput",
    "QuizQuestionResponse",
    "QuizResponse",
    "QuizStatus",
    "QuizStudentQuestionResponse",
    "QuizUpdateRequest",
    "Submission",
    "SubmissionGradeRequest",
    "SubmissionResponse",
    "SubmissionStatus",
    "learning_router",
]
