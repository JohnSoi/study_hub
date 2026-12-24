"""
Сборка маршрутизаторов HTTP API версии 1.
"""

from fastapi import APIRouter

from app.modules.identity import auth_router
from app.modules.organization import organization_router

from .meta import router as meta_router

router: APIRouter = APIRouter()
router.include_router(meta_router)
router.include_router(auth_router)
router.include_router(organization_router)
