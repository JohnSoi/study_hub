"""
Пользовательские типы и перечисления ядра приложения.
"""

from enum import StrEnum


class TokenType(StrEnum):
    """
    Тип JWT-токена.

    Notes:
        Используется в claim `type` и при проверке ожидаемого типа в `decode_token`.

    Examples:
        >>> TokenType.ACCESS.value
        'access'
    """

    ACCESS = "access"
    REFRESH = "refresh"


class UserRole(StrEnum):
    """
    Основная роль пользователя StudyHub.

    Notes:
        У пользователя одна основная роль; совмещение выражается назначениями.

    Examples:
        >>> UserRole.STUDENT.value
        'student'
    """

    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"
    PARENT = "parent"
    DIRECTOR = "director"
    ACADEMIC_HEAD = "academic_head"
    MANAGER = "manager"


class CreatedVia(StrEnum):
    """
    Источник создания сущности.

    Notes:
        Сущности, созданные через MCP, помечаются значением `mcp`.

    Examples:
        >>> CreatedVia.MCP.value
        'mcp'
    """

    WEB = "web"
    API = "api"
    MCP = "mcp"
    CLI = "cli"
    SYSTEM = "system"


class LessonFormat(StrEnum):
    """
    Формат проведения занятия или занятия в шаблоне расписания.

    Notes:
        Для формата `online` требуется ссылка на видеоконференцию.

    Examples:
        >>> LessonFormat.ONLINE.value
        'online'
    """

    OFFLINE = "offline"
    ONLINE = "online"


class Locale(StrEnum):
    """
    Локаль переводимых полей и интерфейсных текстов.

    Notes:
        Первая версия поддерживает `ru` и `en` с фолбэком на `ru`.

    Examples:
        >>> Locale.RU.value
        'ru'
    """

    RU = "ru"
    EN = "en"
