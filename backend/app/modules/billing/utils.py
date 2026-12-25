"""
Вспомогательные функции модуля billing: время, идемпотентность и ссылки.
"""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core import UnprocessableError, hash_token

from .consts import (
    ATTENDANCE_REFERENCE_PREFIX,
    PAYMENT_IDEMPOTENCY_PATTERN,
    PAYMENT_IDEMPOTENCY_PREFIX,
)


def normalize_billing_utc(value: datetime) -> datetime:
    """
    Приводит дату и время к UTC.

    Args:
        value: Дата и время с часовым поясом или без него.

    Returns:
        datetime: Осознанное время в UTC.

    Notes:
        Наивные значения трактуются как UTC.

    Examples:
        >>> normalize_billing_utc(datetime(2027, 1, 10, 18, 0)).isoformat()
        '2027-01-10T18:00:00+00:00'
    """

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def normalize_payment_idempotency_key(value: str | None) -> str | None:
    """
    Проверяет и очищает заголовок `Idempotency-Key` платежа.

    Args:
        value: Значение заголовка или `None`.

    Returns:
        str | None: Очищенный ключ или `None`, если заголовок не передан.

    Raises:
        UnprocessableError: Если ключ не соответствует допустимому формату
            (`invalid_idempotency_key`).

    Notes:
        Допустимы латинские буквы, цифры, `.`, `_`, `:` и `-` длиной до 80.

    Examples:
        >>> normalize_payment_idempotency_key("mobile-pay-1")
        'mobile-pay-1'
    """

    if value is None:
        return None

    cleaned: str = value.strip()

    if PAYMENT_IDEMPOTENCY_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Некорректный заголовок Idempotency-Key.", code="invalid_idempotency_key")

    return cleaned


def build_payment_idempotency_key(actor_id: UUID, key: str) -> str:
    """
    Строит уникальный ключ идемпотентности платежа для БД.

    Args:
        actor_id: UUID сотрудника, записывающего платёж.
        key: Значение заголовка `Idempotency-Key`.

    Returns:
        str: Ключ вида `payment:{actor_id}:{sha256}` длиной не более 109 символов.

    Notes:
        Хэш исключает попадание произвольной строки в БД; префикс с UUID
        делает ключи разных сотрудников независимыми.

    Examples:
        >>> key = build_payment_idempotency_key(actor_id, "mobile-pay-1")
    """

    return f"{PAYMENT_IDEMPOTENCY_PREFIX}{actor_id}:{hash_token(key)}"


def build_auto_payment_idempotency_key(actor_id: UUID) -> str:
    """
    Генерирует резервный ключ идемпотентности, если заголовок не передан.

    Args:
        actor_id: UUID сотрудника, записывающего платёж.

    Returns:
        str: Уникальный ключ вида `payment:{actor_id}:auto:{hex}`.

    Notes:
        Позволяет сохранять платежи без заголовка, не нарушая UNIQUE.

    Examples:
        >>> key = build_auto_payment_idempotency_key(actor_id)
    """

    return f"{PAYMENT_IDEMPOTENCY_PREFIX}{actor_id}:auto:{uuid4().hex}"


def build_attendance_reference(attendance_id: UUID) -> str:
    """
    Строит ссылку журнала списаний на отметку посещаемости.

    Args:
        attendance_id: UUID отметки посещаемости.

    Returns:
        str: Строка вида `attendance:{uuid}`.

    Notes:
        Используется как `reference` записей `attendance_charge` и компенсаций.

    Examples:
        >>> build_attendance_reference(attendance_id)
        'attendance:...'
    """

    return f"{ATTENDANCE_REFERENCE_PREFIX}{attendance_id}"


def calculate_remaining_lessons(lessons_total: int, lessons_used: int) -> int:
    """
    Вычисляет остаток занятий в абонементе.

    Args:
        lessons_total: Общее количество занятий в абонементе.
        lessons_used: Использованное количество занятий.

    Returns:
        int: Неотрицательный остаток занятий.

    Notes:
        Используется уведомлениями `subscription.low` и ответами API.

    Examples:
        >>> calculate_remaining_lessons(8, 6)
        2
    """

    return max(0, lessons_total - lessons_used)


__all__ = [
    "build_attendance_reference",
    "build_auto_payment_idempotency_key",
    "build_payment_idempotency_key",
    "calculate_remaining_lessons",
    "normalize_billing_utc",
    "normalize_payment_idempotency_key",
]
