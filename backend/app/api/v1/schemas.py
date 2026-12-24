"""
Pydantic-схемы HTTP API версии 1.
"""

from pydantic import BaseModel, Field

from .types import HealthState, HealthStatus


class AppVersionInfo(BaseModel):
    """
    Минимальные поддерживаемые версии мобильного приложения по платформам.

    Attributes:
        android: Минимальная версия приложения для Android.
        ios: Минимальная версия приложения для iOS.

    Notes:
        Значения берутся из `MIN_APP_VERSION_ANDROID` и `MIN_APP_VERSION_IOS`.

    Examples:
        >>> AppVersionInfo(android="1.0.0", ios="1.0.0")
    """

    android: str = Field(description="Минимальная версия для Android.")
    ios: str = Field(description="Минимальная версия для iOS.")


class MetaResponse(BaseModel):
    """
    Ответ служебного эндпоинта метаданных API.

    Attributes:
        api_version: Версия API (`v1`).
        min_app_version: Минимальные версии мобильного приложения по платформам.

    Notes:
        Мобильный клиент сравнивает свою версию с `min_app_version` своей платформы.

    Examples:
        >>> MetaResponse(api_version="v1", min_app_version=AppVersionInfo(android="1.0.0", ios="1.0.0"))
    """

    api_version: str = Field(description="Версия API.")
    min_app_version: AppVersionInfo = Field(description="Минимальные версии мобильных приложений.")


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
