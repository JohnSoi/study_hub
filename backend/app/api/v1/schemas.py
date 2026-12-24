"""
Pydantic-схемы HTTP API версии 1.
"""

from pydantic import BaseModel, Field

from .types import HealthState, HealthStatus


class HealthResponse(BaseModel):
    """
    Ответ служебного эндпоинта проверки состояния системы.

    Attributes:
        status: Общий статус системы (`ok` или `error`).
        db: Статус подключения к PostgreSQL.
        redis: Статус подключения к Redis.
        storage: Статус файлового хранилища.

    Notes:
        Каждый компонент проверяется независимо; при ошибке хотя бы одного
        из них эндпоинт возвращает HTTP 503 с теми же полями.

    Examples:
        >>> HealthResponse(status="ok", db="ok", redis="ok", storage="ok").model_dump()
        {'status': 'ok', 'db': 'ok', 'redis': 'ok', 'storage': 'ok'}
    """

    status: HealthStatus = Field(description="Общий статус системы.")
    db: HealthState = Field(description="Статус подключения к PostgreSQL.")
    redis: HealthState = Field(description="Статус подключения к Redis.")
    storage: HealthState = Field(description="Статус файлового хранилища.")
