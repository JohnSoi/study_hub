"""
Точка входа FastAPI-приложения StudyHub.
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_v1_router, health_router, metrics_router
from app.core import (
    API_V1_PREFIX,
    APP_VERSION,
    REQUEST_ID_HEADER,
    RequestContextMiddleware,
    close_redis,
    dispose_engine,
    register_exception_handlers,
    settings,
    setup_logging,
    setup_sentry,
    setup_tracing,
    shutdown_tracing,
)
from app.modules.notifications import run_notification_worker
from app.modules.organization import run_branch_closure_worker
from app.modules.schedule import run_meeting_link_worker


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """
    Управляет жизненным циклом приложения и освобождает ресурсы при остановке.

    Args:
        _app: Экземпляр FastAPI, переданный менеджером контекста.

    Yields:
        None: Управление возвращается приложению на время его работы.

    Notes:
        На запуске стартует фоновая проверка дат закрытия филиалов; на остановке
        задача отменяется, закрываются пул PostgreSQL и соединения Redis.

    Examples:
        >>> async with lifespan(app):
        ...     pass
    """
    closure_task: asyncio.Task[None] = asyncio.create_task(run_branch_closure_worker())
    meeting_link_task: asyncio.Task[None] = asyncio.create_task(run_meeting_link_worker())
    notification_task: asyncio.Task[None] = asyncio.create_task(run_notification_worker())

    try:
        yield
    finally:
        closure_task.cancel()
        meeting_link_task.cancel()
        notification_task.cancel()

        with suppress(asyncio.CancelledError):
            await closure_task

        with suppress(asyncio.CancelledError):
            await meeting_link_task

        with suppress(asyncio.CancelledError):
            await notification_task

        shutdown_tracing()
        await dispose_engine()
        await close_redis()


def create_app() -> FastAPI:
    """
    Создаёт и настраивает экземпляр FastAPI-приложения.

    Returns:
        FastAPI: Приложение с CORS, служебным health-маршрутом и API v1.

    Notes:
        CORS разрешает credentialed-запросы только origins из `Settings` и
        раскрывает заголовок `X-Request-ID`; логирование настроено через
        `setup_logging`, а middleware назначает request id и пишет метрики.

    Examples:
        >>> application = create_app()
        >>> application.title
        'StudyHub'
    """
    setup_logging()
    setup_sentry()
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
        expose_headers=[REQUEST_ID_HEADER],
    )
    application.add_middleware(RequestContextMiddleware)
    application.include_router(metrics_router)
    application.include_router(health_router)
    application.include_router(api_v1_router, prefix=API_V1_PREFIX)
    setup_tracing(application)

    return application


app: FastAPI = create_app()
