"""
Перечисления модуля catalog.
"""

from enum import StrEnum


class CourseStatus(StrEnum):
    """
    Статус жизненного цикла курса.

    Notes:
        Публичный курс должен иметь статус `published` и флаг `is_public`.

    Examples:
        >>> CourseStatus.PUBLISHED.value
        'published'
    """

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class CourseDelivery(StrEnum):
    """
    Формат проведения курса.

    Notes:
        `online` помечает онлайн-only курс, группы которого создаются в онлайн-филиале.

    Examples:
        >>> CourseDelivery.ONLINE.value
        'online'
    """

    OFFLINE = "offline"
    ONLINE = "online"
