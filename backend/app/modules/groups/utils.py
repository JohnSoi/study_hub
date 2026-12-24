"""
Вспомогательные функции модуля groups: время, статусы и проверки.
"""

from datetime import time
from typing import Any

from app.core import ConflictError, UnprocessableError

from .consts import ALLOWED_STATUS_TRANSITIONS, LOCAL_TIME_PATTERN
from .models import Group
from .types import GroupStatus


def parse_local_time(value: str) -> time:
    """
    Разбирает локальное время в формате HH:MM.

    Args:
        value: Строка времени `HH:MM`.

    Returns:
        time: Объект времени без часового пояса.

    Raises:
        UnprocessableError: Если строка не соответствует формату HH:MM.

    Notes:
        Используется для шаблонов расписания групп.

    Examples:
        >>> parse_local_time("18:30")
        datetime.time(18, 30)
    """
    cleaned: str = value.strip()

    if LOCAL_TIME_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Время должно быть в формате HH:MM.", code="invalid_local_time")

    hours, minutes = cleaned.split(":", 1)
    return time(hour=int(hours), minute=int(minutes))


def format_local_time(value: time) -> str:
    """
    Форматирует локальное время как HH:MM.

    Args:
        value: Объект времени.

    Returns:
        str: Строка `HH:MM`.

    Notes:
        Используется в DTO шаблонов расписания.

    Examples:
        >>> format_local_time(time(18, 0))
        '18:00'
    """
    return f"{value.hour:02d}:{value.minute:02d}"


def ensure_transition_allowed(current: GroupStatus, target: GroupStatus) -> None:
    """
    Проверяет допустимость перехода статуса группы.

    Args:
        current: Текущий статус группы.
        target: Желаемый статус группы.

    Raises:
        ConflictError: С кодом `invalid_status_transition`, если переход запрещён.

    Notes:
        Разрешённые переходы заданы в `ALLOWED_STATUS_TRANSITIONS` (§7.1).

    Examples:
        >>> ensure_transition_allowed(GroupStatus.DRAFT, GroupStatus.RECRUITING)
    """

    if target not in ALLOWED_STATUS_TRANSITIONS[current]:
        raise ConflictError(
            f"Недопустимый переход статуса группы: {current.value} -> {target.value}.",
            code="invalid_status_transition",
        )


def validate_group_update_dates(group: Group, updates: dict[str, Any]) -> None:
    """
    Проверяет итоговый порядок дат начала и окончания группы.

    Args:
        group: Текущая группа.
        updates: Подготовленные изменения полей.

    Raises:
        UnprocessableError: Если дата окончания раньше даты начала.

    Notes:
        Учитывает как новые, так и существующие значения полей.

    Examples:
        >>> validate_group_update_dates(group, {"end_date": new_end})
    """
    next_start: Any = updates.get("start_date", group.start_date)
    next_end: Any = updates.get("end_date", group.end_date)

    if next_end is not None and next_start is not None and next_end < next_start:
        raise UnprocessableError("Дата окончания не может быть раньше даты начала.", code="invalid_date_range")


def validate_group_capacity_update(new_capacity: int, active_count: int) -> None:
    """
    Проверяет, что новая вместимость не меньше числа активных студентов.

    Args:
        new_capacity: Новая вместимость группы.
        active_count: Текущее число активных студентов.

    Raises:
        ConflictError: С кодом `capacity_below_enrolled`.

    Notes:
        Используется при обновлении группы.

    Examples:
        >>> validate_group_capacity_update(12, 5)
    """

    if new_capacity < active_count:
        raise ConflictError("Вместимость меньше числа активных студентов.", code="capacity_below_enrolled")


def apply_group_update_fields(group: Group, updates: dict[str, Any]) -> None:
    """
    Применяет подготовленные скалярные изменения к модели группы.

    Args:
        group: Изменяемая группа.
        updates: Словарь изменённых полей.

    Notes:
        Поддерживает title, start_date, end_date, capacity и is_public.

    Examples:
        >>> apply_group_update_fields(group, {"capacity": 12})
    """

    if "title" in updates and updates["title"] is not None:
        group.title = str(updates["title"]).strip()

    if "start_date" in updates and updates["start_date"] is not None:
        group.start_date = updates["start_date"]

    if "end_date" in updates:
        group.end_date = updates["end_date"]

    if "capacity" in updates and updates["capacity"] is not None:
        group.capacity = int(updates["capacity"])

    if "is_public" in updates and updates["is_public"] is not None:
        group.is_public = bool(updates["is_public"])


__all__ = [
    "apply_group_update_fields",
    "ensure_transition_allowed",
    "format_local_time",
    "parse_local_time",
    "validate_group_capacity_update",
    "validate_group_update_dates",
]
