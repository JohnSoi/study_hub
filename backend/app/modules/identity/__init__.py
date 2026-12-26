"""
Публичный API модуля identity.
"""

from typing import TYPE_CHECKING, Any

from .models import ApiKey, CalendarFeedToken, User, UserDevice
from .schemas import (
    ChangePasswordRequest,
    DeviceResponse,
    IssuedTokens,
    LoginRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RefreshSessionRecord,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from .services import (
    anonymize_user_account,
    anonymize_user_devices,
    count_active_admins,
    create_admin_account,
    create_user_account,
    get_user_by_email,
    get_user_by_id,
    list_user_devices,
    list_users,
    register_or_update_device,
    revoke_all_user_sessions,
    update_user_account,
)
from .types import DevicePlatform, RefreshTokenStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    auth_router: APIRouter
    devices_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутеры, чтобы избежать циклического импорта с app.api.deps."""

    if name == "auth_router":
        from .api import router

        return router

    if name == "devices_router":
        from .api import devices_router

        return devices_router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "ApiKey",
    "CalendarFeedToken",
    "ChangePasswordRequest",
    "DevicePlatform",
    "DeviceResponse",
    "IssuedTokens",
    "LoginRequest",
    "ProfileUpdateRequest",
    "RefreshRequest",
    "RefreshSessionRecord",
    "RefreshTokenStatus",
    "RegisterRequest",
    "TokenResponse",
    "User",
    "UserDevice",
    "UserResponse",
    "anonymize_user_account",
    "anonymize_user_devices",
    "auth_router",
    "count_active_admins",
    "create_admin_account",
    "create_user_account",
    "devices_router",
    "get_user_by_email",
    "get_user_by_id",
    "list_user_devices",
    "list_users",
    "register_or_update_device",
    "revoke_all_user_sessions",
    "update_user_account",
]
