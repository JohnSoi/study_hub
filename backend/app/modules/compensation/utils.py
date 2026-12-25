"""
Вспомогательные функции модуля compensation: округление и месячные периоды.
"""

import calendar
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal

from app.core import UnprocessableError

from .consts import PERIOD_PATTERN


def normalize_compensation_utc(value: datetime) -> datetime:
    """
    Приводит дату и время к UTC.

    Args:
        value: Дата и время с часовым поясом или без него.

    Returns:
        datetime: Осознанное время в UTC.

    Notes:
        Наивные значения трактуются как UTC.

    Examples:
        >>> normalize_compensation_utc(datetime(2027, 1, 10, 18, 0)).isoformat()
        '2027-01-10T18:00:00+00:00'
    """

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def format_period_key(value: datetime) -> str:
    """
    Формирует ключ выплатного периода `YYYY-MM` по дате.

    Args:
        value: Дата и время.

    Returns:
        str: Ключ периода в UTC.

    Notes:
        Используется для привязки начислений к месячному периоду филиала.

    Examples:
        >>> format_period_key(datetime(2027, 3, 15, tzinfo=UTC))
        '2027-03'
    """
    normalized: datetime = normalize_compensation_utc(value)

    return f"{normalized.year:04d}-{normalized.month:02d}"


def validate_period_key(value: str) -> str:
    """
    Проверяет формат ключа выплатного периода `YYYY-MM`.

    Args:
        value: Проверяемая строка периода.

    Returns:
        str: Проверенный ключ периода.

    Raises:
        UnprocessableError: Если формат периода некорректен (`invalid_period`).

    Notes:
        Допустимы только существующие месяцы 01–12.

    Examples:
        >>> validate_period_key("2027-03")
        '2027-03'
    """
    cleaned: str = value.strip()

    if PERIOD_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Период должен быть в формате YYYY-MM.", code="invalid_period")

    return cleaned


def add_months(value: datetime, months: int) -> datetime:
    """
    Прибавляет календарные месяцы к дате с сохранением UTC.

    Args:
        value: Исходная дата и время.
        months: Количество месяцев (неотрицательное).

    Returns:
        datetime: Дата через указанное число месяцев.

    Notes:
        Если исходный день отсутствует в целевом месяце, берётся последний день
        месяца (например, 31 января + 1 месяц = 28/29 февраля).

    Examples:
        >>> add_months(datetime(2027, 1, 31, tzinfo=UTC), 1).day
        28
    """
    base: datetime = normalize_compensation_utc(value)
    total_months: int = base.year * 12 + (base.month - 1) + months
    target_year: int = total_months // 12
    target_month: int = total_months % 12 + 1
    last_day: int = calendar.monthrange(target_year, target_month)[1]
    target_day: int = min(base.day, last_day)

    return base.replace(year=target_year, month=target_month, day=target_day)


def apply_rate_coefficient(amount_minor: int, rate_coefficient: Decimal) -> int:
    """
    Умножает ставку на коэффициент группы с банковским округлением.

    Args:
        amount_minor: Ставка в минорных единицах.
        rate_coefficient: Коэффициент группы (например, `0.70`).

    Returns:
        int: Итоговая сумма в минорных единицах, округлённая до целого.

    Notes:
        Используется банковское округление `ROUND_HALF_EVEN` до минорной единицы.

    Examples:
        >>> apply_rate_coefficient(10000, Decimal("0.70"))
        7000
    """
    exact: Decimal = Decimal(amount_minor) * Decimal(rate_coefficient)

    return int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))


def apply_percent_bp(amount_minor: int, percent_bp: int) -> int:
    """
    Вычисляет процент от суммы в базисных пунктах.

    Args:
        amount_minor: Сумма платежа в минорных единицах.
        percent_bp: Процент в базисных пунктах (1% = 100).

    Returns:
        int: Сумма процента в минорных единицах с банковским округлением.

    Notes:
        Используется начислением менеджеру за первый платёж.

    Examples:
        >>> apply_percent_bp(100000, 500)
        5000
    """
    exact: Decimal = Decimal(amount_minor) * Decimal(percent_bp) / Decimal(10000)

    return int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))


__all__ = [
    "add_months",
    "apply_percent_bp",
    "apply_rate_coefficient",
    "format_period_key",
    "normalize_compensation_utc",
    "validate_period_key",
]
