"""
Утилиты модуля notifications: формирование безопасных push-данных перехода.
"""

from typing import Any

from .consts import (
    PUSH_DATA_ENTITY_ID_KEY,
    PUSH_DATA_TYPE_KEY,
    PUSH_ENTITY_KEYS_BY_EVENT_TYPE,
)


def build_push_data(event_type: str, payload: dict[str, Any]) -> dict[str, str]:
    """
    Формирует безопасные data-поля FCM для перехода на экран сущности.

    Args:
        event_type: Тип доменного события.
        payload: Payload outbox-события без PII.

    Returns:
        dict[str, str]: Словарь с `type` и, если найден, `entity_id`.

    Notes:
        В push передаются только тип события и UUID сущности; тексты и
        персональные данные в data не попадают.

    Examples:
        >>> build_push_data("lesson.reminder", {"lesson_id": "lesson-1"})
        {'type': 'lesson.reminder', 'entity_id': 'lesson-1'}
    """

    data: dict[str, str] = {PUSH_DATA_TYPE_KEY: event_type}

    for key in PUSH_ENTITY_KEYS_BY_EVENT_TYPE.get(event_type, ()):
        raw_value: Any = payload.get(key)

        if raw_value is not None and str(raw_value):
            data[PUSH_DATA_ENTITY_ID_KEY] = str(raw_value)
            break

    return data


__all__ = ["build_push_data"]
