"""
Публичный API модуля crm.
"""

from typing import TYPE_CHECKING, Any

from .lead_accept_services import accept_lead
from .lead_services import (
    anonymize_expired_leads,
    assign_lead,
    build_lead_response,
    create_staff_lead,
    get_lead_or_404,
    get_visible_lead,
    list_leads,
    reject_lead,
    update_lead,
)
from .models import Lead
from .schemas import (
    LeadAcceptRequest,
    LeadAcceptResponse,
    LeadAssignRequest,
    LeadCreateRequest,
    LeadRejectRequest,
    LeadResponse,
    LeadUpdateRequest,
)
from .services import create_site_lead
from .types import LeadSource, LeadStatus

if TYPE_CHECKING:
    from fastapi import APIRouter

    crm_router: APIRouter


def __getattr__(name: str) -> Any:
    """Лениво импортирует роутер, чтобы не тянуть FastAPI при импорте моделей."""

    if name == "crm_router":
        from .api import router

        return router

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Lead",
    "LeadAcceptRequest",
    "LeadAcceptResponse",
    "LeadAssignRequest",
    "LeadCreateRequest",
    "LeadRejectRequest",
    "LeadResponse",
    "LeadSource",
    "LeadStatus",
    "LeadUpdateRequest",
    "accept_lead",
    "anonymize_expired_leads",
    "assign_lead",
    "build_lead_response",
    "create_site_lead",
    "create_staff_lead",
    "crm_router",
    "get_lead_or_404",
    "get_visible_lead",
    "list_leads",
    "reject_lead",
    "update_lead",
]
