"""
Служебный эндпоинт метаданных API: версия и минимальные версии приложений.
"""

from fastapi import APIRouter

from app.core import settings

from .schemas import AppVersionInfo, MetaResponse

router: APIRouter = APIRouter(tags=["meta"])


@router.get("/meta", response_model=MetaResponse, summary="Метаданные API")
async def get_meta() -> MetaResponse:
    """
    Возвращает версию API и минимальные поддерживаемые версии мобильных приложений.

    Returns:
        MetaResponse: Версия API и минимальные версии для Android/iOS.

    Notes:
        Эндпоинт публичный; мобильный клиент с версией ниже минимальной
        показывает экран обновления.

    Examples:
        >>> # GET /api/v1/meta -> 200
        >>> # {"api_version": "v1", "min_app_version": {"android": "1.0.0", "ios": "1.0.0"}}
    """
    return MetaResponse(
        api_version="v1",
        min_app_version=AppVersionInfo(
            android=settings.min_app_version_android,
            ios=settings.min_app_version_ios,
        ),
    )
