"""
Публичный API модуля catalog.
"""

from typing import TYPE_CHECKING, Any

from .models import (
    Course,
    CoursePlanItem,
    CoursePlanVersion,
    CourseTranslation,
    SubscriptionPlan,
    TeacherProfile,
)
from .schemas import (
    CourseCreateRequest,
    CourseDetailResponse,
    CoursePlanItemCreateRequest,
    CoursePlanItemResponse,
    CoursePlanItemUpdateRequest,
    CoursePlanVersionResponse,
    CourseResponse,
    CourseTranslationInput,
    CourseTranslationResponse,
    CourseUpdateRequest,
    SubscriptionPlanCreateRequest,
    SubscriptionPlanResponse,
    TeacherProfileResponse,
    TeacherProfileUpdateRequest,
)
from .services import (
    build_course_detail,
    create_course,
    create_plan_item,
    create_plan_version,
    create_subscription_plan,
    delete_plan_item,
    ensure_course_writer,
    get_course_or_404,
    get_course_plan_items,
    get_course_translations,
    get_latest_plan_version_number,
    get_plan_item_or_404,
    get_public_course_by_id,
    get_public_course_by_slug,
    get_public_teacher_profile,
    get_public_teacher_profiles_by_ids,
    get_teacher_profile_by_user_id,
    get_teacher_profile_or_404,
    get_teacher_profile_response,
    list_active_course_subscription_plans,
    list_courses,
    list_public_courses,
    list_public_teacher_profiles,
    list_subscription_plans,
    set_teacher_profile_publication,
    update_course,
    update_plan_item,
    update_teacher_profile,
    upsert_course_translations,
)
from .types import CourseDelivery, CourseStatus
from .utils import generate_unique_course_slug

if TYPE_CHECKING:
    from fastapi import APIRouter

    catalog_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "catalog_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Course",
    "CourseCreateRequest",
    "CourseDelivery",
    "CourseDetailResponse",
    "CoursePlanItem",
    "CoursePlanItemCreateRequest",
    "CoursePlanItemResponse",
    "CoursePlanItemUpdateRequest",
    "CoursePlanVersion",
    "CoursePlanVersionResponse",
    "CourseResponse",
    "CourseStatus",
    "CourseTranslation",
    "CourseTranslationInput",
    "CourseTranslationResponse",
    "CourseUpdateRequest",
    "SubscriptionPlan",
    "SubscriptionPlanCreateRequest",
    "SubscriptionPlanResponse",
    "TeacherProfile",
    "TeacherProfileResponse",
    "TeacherProfileUpdateRequest",
    "build_course_detail",
    "catalog_router",
    "create_course",
    "create_plan_item",
    "create_plan_version",
    "create_subscription_plan",
    "delete_plan_item",
    "ensure_course_writer",
    "generate_unique_course_slug",
    "get_course_or_404",
    "get_course_plan_items",
    "get_course_translations",
    "get_latest_plan_version_number",
    "get_plan_item_or_404",
    "get_public_course_by_id",
    "get_public_course_by_slug",
    "get_public_teacher_profile",
    "get_public_teacher_profiles_by_ids",
    "get_teacher_profile_by_user_id",
    "get_teacher_profile_or_404",
    "get_teacher_profile_response",
    "list_active_course_subscription_plans",
    "list_courses",
    "list_public_courses",
    "list_public_teacher_profiles",
    "list_subscription_plans",
    "set_teacher_profile_publication",
    "update_course",
    "update_plan_item",
    "update_teacher_profile",
    "upsert_course_translations",
]
