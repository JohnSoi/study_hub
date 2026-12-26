"""
Сборка маршрутизаторов HTTP API версии 1.
"""

from fastapi import APIRouter

from app.modules.analytics import analytics_router
from app.modules.attendance import attendance_router
from app.modules.billing import billing_router
from app.modules.catalog import catalog_router
from app.modules.compensation import compensation_router
from app.modules.crm import crm_router
from app.modules.feedback import feedback_router
from app.modules.groups import groups_router, guardians_router
from app.modules.identity import auth_router, devices_router
from app.modules.learning import learning_router
from app.modules.notifications import notifications_router
from app.modules.organization import organization_router
from app.modules.public import public_router
from app.modules.schedule import schedule_router

from .meta import router as meta_router

router: APIRouter = APIRouter()
router.include_router(meta_router)
router.include_router(auth_router)
router.include_router(organization_router)
router.include_router(catalog_router)
router.include_router(groups_router)
router.include_router(guardians_router)
router.include_router(schedule_router)
router.include_router(attendance_router)
router.include_router(learning_router)
router.include_router(billing_router)
router.include_router(compensation_router)
router.include_router(crm_router)
router.include_router(feedback_router)
router.include_router(notifications_router)
router.include_router(devices_router)
router.include_router(analytics_router)
router.include_router(public_router)
