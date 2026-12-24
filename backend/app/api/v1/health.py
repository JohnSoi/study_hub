"""
Служебный эндпоинт проверки состояния StudyHub.
"""

import asyncio

from fastapi import APIRouter, Response, status

from app.core import (
    HEALTH_STATE_ERROR,
    HEALTH_STATE_OK,
    check_database,
    check_redis,
    check_storage,
)

from .schemas import HealthResponse

router: APIRouter = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Проверка состояния системы")
async def get_health(response: Response) -> HealthResponse:
    """
    Проверяет доступность PostgreSQL, Redis и файлового хранилища.

    Args:
        response: Объект ответа FastAPI для установки статуса 503 при сбое.

    Returns:
        HealthResponse: Статусы общего состояния и каждого компонента.

    Notes:
        Проверки выполняются параллельно; при любой ошибке выставляется
        HTTP 503, но тело ответа сохраняет структуру `HealthResponse`.

    Examples:
        >>> # GET /health -> 200
        >>> # {"status": "ok", "db": "ok", "redis": "ok", "storage": "ok"}
    """
    checks: tuple[bool, bool, bool] = await asyncio.gather(
        check_database(),
        check_redis(),
        check_storage(),
    )
    db_ok, redis_ok, storage_ok = checks
    all_ok: bool = db_ok and redis_ok and storage_ok

    if not all_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status=HEALTH_STATE_OK if all_ok else HEALTH_STATE_ERROR,
        db=HEALTH_STATE_OK if db_ok else HEALTH_STATE_ERROR,
        redis=HEALTH_STATE_OK if redis_ok else HEALTH_STATE_ERROR,
        storage=HEALTH_STATE_OK if storage_ok else HEALTH_STATE_ERROR,
    )
