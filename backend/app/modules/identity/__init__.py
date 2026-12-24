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
from .services import create_admin_account, get_user_by_id
from .types import DevicePlatform, RefreshTokenStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    auth_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы избежать циклического импорта с app.api.deps."""

    if name == "auth_router":
        from .api import router

        return router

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
    "auth_router",
    "create_admin_account",
    "get_user_by_id",
]
