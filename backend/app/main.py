"""
Точка входа FastAPI-приложения StudyHub.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_v1_router, health_router
from app.core import API_V1_PREFIX, APP_VERSION, close_redis, dispose_engine, register_exception_handlers, settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """
    Управляет жизненным циклом приложения и освобождает ресурсы при остановке.

    Args:
        _app: Экземпляр FastAPI, переданный менеджером контекста.

    Yields:
        None: Управление возвращается приложению на время его работы.

    Notes:
        На остановке закрываются пул PostgreSQL и соединения Redis.

    Examples:
        >>> async with lifespan(app):
        ...     pass
    """
    yield
    await dispose_engine()
    await close_redis()


def create_app() -> FastAPI:
    """
    Создаёт и настраивает экземпляр FastAPI-приложения.

    Returns:
        FastAPI: Приложение с CORS, служебным health-маршрутом и API v1.

    Notes:
        CORS разрешает credentialed-запросы только origins из `Settings`.

    Examples:
        >>> application = create_app()
        >>> application.title
        'StudyHub'
    """
    application: FastAPI = FastAPI(
        title=settings.app_name,
        version=APP_VERSION,
        lifespan=lifespan,
    )
    register_exception_handlers(application)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(health_router)
    application.include_router(api_v1_router, prefix=API_V1_PREFIX)

    return application


app: FastAPI = create_app()
