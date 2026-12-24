"""
Перечисления модуля organization.
"""

from enum import StrEnum


class StaffAccessLevel(StrEnum):
    """
    Уровень доступа сотрудника к филиалу.

    Notes:
        `view` разрешает только просмотр, `manage` — изменение данных филиала.

    Examples:
        >>> StaffAccessLevel.MANAGE.value
        'manage'
    """

    VIEW = "view"
    MANAGE = "manage"
