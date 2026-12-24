"""
Публичный API модуля organization.
"""

from typing import TYPE_CHECKING, Any

from .admin_services import (
    anonymize_admin_user,
    create_admin_user,
    ensure_not_last_admin,
    ensure_role_update_allowed,
    ensure_user_admin_role,
    ensure_user_manageable,
    export_admin_user_data,
    list_admin_users,
    resolve_admin_user_filters,
    resolve_user_creation_branch,
    update_admin_user,
)
from .models import Branch, BranchFeature, StaffBranchAccess
from .schemas import (
    AdminUserCreateRequest,
    AdminUserExportResponse,
    AdminUserListResponse,
    AdminUserResponse,
    AdminUserUpdateRequest,
    BranchActiveResources,
    BranchCloseRequest,
    BranchCreateRequest,
    BranchFeatureResponse,
    BranchFeatureUpdateRequest,
    BranchResourceGroup,
    BranchResourceTeacher,
    BranchResponse,
    BranchUpdateRequest,
    StaffAccessCreateRequest,
    StaffAccessResponse,
    StaffAccessUpdateRequest,
    VisibleBranches,
)
from .services import (
    assign_staff_access,
    close_branch,
    create_branch,
    ensure_branch_has_no_active_resources,
    ensure_branch_manager_role,
    get_branch_active_resources,
    get_branch_by_id,
    get_manageable_branch,
    get_public_branch_by_id,
    get_visible_branch,
    list_branch_features,
    list_branch_staff,
    list_public_branches,
    list_visible_branches,
    process_due_branch_closures,
    reopen_branch,
    resolve_visible_branches,
    set_branch_feature,
    update_branch,
    update_staff_access,
)
from .types import StaffAccessLevel
from .utils import (
    build_staff_access_response,
    ensure_branch_open,
    is_branch_closed,
    normalize_currency,
    prepare_branch_updates,
    validate_branch_city,
    validate_feature_key,
    validate_timezone,
)
from .worker import run_branch_closure_worker

if TYPE_CHECKING:
    from fastapi import APIRouter

    organization_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "organization_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "AdminUserCreateRequest",
    "AdminUserExportResponse",
    "AdminUserListResponse",
    "AdminUserResponse",
    "AdminUserUpdateRequest",
    "Branch",
    "BranchActiveResources",
    "BranchCloseRequest",
    "BranchCreateRequest",
    "BranchFeature",
    "BranchFeatureResponse",
    "BranchFeatureUpdateRequest",
    "BranchResourceGroup",
    "BranchResourceTeacher",
    "BranchResponse",
    "BranchUpdateRequest",
    "StaffAccessCreateRequest",
    "StaffAccessLevel",
    "StaffAccessResponse",
    "StaffAccessUpdateRequest",
    "StaffBranchAccess",
    "VisibleBranches",
    "anonymize_admin_user",
    "assign_staff_access",
    "build_staff_access_response",
    "close_branch",
    "create_admin_user",
    "create_branch",
    "ensure_branch_has_no_active_resources",
    "ensure_branch_manager_role",
    "ensure_branch_open",
    "ensure_not_last_admin",
    "ensure_role_update_allowed",
    "ensure_user_admin_role",
    "ensure_user_manageable",
    "export_admin_user_data",
    "get_branch_active_resources",
    "get_branch_by_id",
    "get_manageable_branch",
    "get_public_branch_by_id",
    "get_visible_branch",
    "is_branch_closed",
    "list_admin_users",
    "list_branch_features",
    "list_branch_staff",
    "list_public_branches",
    "list_visible_branches",
    "normalize_currency",
    "organization_router",
    "prepare_branch_updates",
    "process_due_branch_closures",
    "reopen_branch",
    "resolve_admin_user_filters",
    "resolve_user_creation_branch",
    "resolve_visible_branches",
    "run_branch_closure_worker",
    "set_branch_feature",
    "update_admin_user",
    "update_branch",
    "update_staff_access",
    "validate_branch_city",
    "validate_feature_key",
    "validate_timezone",
]
