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
