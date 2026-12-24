"""
Перечисления модуля identity.
"""

from enum import StrEnum


class DevicePlatform(StrEnum):
    """
    Платформа зарегистрированного устройства пользователя.

    Notes:
        Мобильные клиенты используют `android` и `ios`, web-клиент — `web`.

    Examples:
        >>> DevicePlatform.ANDROID.value
        'android'
    """

    ANDROID = "android"
    IOS = "ios"
    WEB = "web"


class RefreshTokenStatus(StrEnum):
    """
    Статус refresh-токена в Redis-хранилище.

    Notes:
        `rotated` хранится для reuse-детекции: повтор такого токена
        отзывает всё семейство.

    Examples:
        >>> RefreshTokenStatus.ACTIVE.value
        'active'
    """

    ACTIVE = "active"
    ROTATED = "rotated"
    REVOKED = "revoked"
