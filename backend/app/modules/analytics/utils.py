"""
Вспомогательные функции модуля analytics: периоды и доли.
"""

from collections.abc import Iterable
from datetime import UTC, date, datetime, time, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from zoneinfo import ZoneInfo

from app.core import UnprocessableError, settings

from .consts import (
    DEFAULT_TIMEZONE,
    HOURS_QUANT,
    HUNDRED,
    INVALID_QUERY_CODE,
    INVALID_QUERY_MESSAGE,
    MIN_ANALYTICS_DATE,
    PERCENT_QUANT,
)


def raise_invalid_query() -> None:
    """
    Выбрасывает единую ошибку невалидных параметров отчёта.

    Raises:
        UnprocessableError: С кодом `invalid_query`.

    Notes:
        Используется для дат, часового пояса и слишком длинного диапазона.

    Examples:
        >>> raise_invalid_query()
    """

    raise UnprocessableError(INVALID_QUERY_MESSAGE, code=INVALID_QUERY_CODE)


def resolve_analytics_timezone(timezone_name: str | None, default_timezone: str) -> ZoneInfo:
    """
    Проверяет и возвращает часовой пояс отчёта.

    Args:
        timezone_name: Часовой пояс из запроса или `None`.
        default_timezone: Часовой пояс по умолчанию (например, филиала).

    Returns:
        ZoneInfo: Разобранный часовой пояс.

    Raises:
        UnprocessableError: Если часовой пояс неизвестен (`invalid_query`).

    Notes:
        При отсутствии `tz` используется часовой пояс объекта отчёта.

    Examples:
        >>> zone = resolve_analytics_timezone(None, "Europe/Moscow")
    """
    candidate: str = (timezone_name or default_timezone or DEFAULT_TIMEZONE).strip()

    try:
        return ZoneInfo(candidate)
    except (KeyError, ValueError):
        raise_invalid_query()

    raise AssertionError("unreachable")


def validate_analytics_dates(from_date: date, to_date: date, zone: ZoneInfo) -> None:
    """
    Проверяет границы периода отчёта.

    Args:
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        zone: Часовой пояс периода.

    Raises:
        UnprocessableError: Если даты раньше 1970-01-01, в будущем, начало позже
            конца или диапазон превышает `ANALYTICS_MAX_RANGE_DAYS`.

    Notes:
        Будущность определяется по текущей локальной дате в часовом поясе отчёта;
        ограничение длины включает границы (`to - from <= max_days`).

    Examples:
        >>> validate_analytics_dates(date(2027, 1, 1), date(2027, 1, 31), ZoneInfo("UTC"))
    """

    if from_date < MIN_ANALYTICS_DATE or to_date < MIN_ANALYTICS_DATE:
        raise_invalid_query()

    if from_date > to_date:
        raise_invalid_query()

    max_days: int = settings.analytics_max_range_days
    span_days: int = (to_date - from_date).days

    if span_days > max_days:
        raise_invalid_query()

    today_local: date = datetime.now(zone).date()

    if from_date > today_local or to_date > today_local:
        raise_invalid_query()


def period_bounds_utc(from_date: date, to_date: date, zone: ZoneInfo) -> tuple[datetime, datetime]:
    """
    Преобразует локальные даты периода в полуоткрытый интервал UTC.

    Args:
        from_date: Начальная локальная дата (включительно).
        to_date: Конечная локальная дата (включительно).
        zone: Часовой пояс отчёта.

    Returns:
        tuple[datetime, datetime]: Начало первого дня и начало дня после
        последнего в UTC (граница не включается).

    Notes:
        Учитывает смещение и переходы на летнее время через `ZoneInfo`.

    Examples:
        >>> start, end = period_bounds_utc(date(2027, 1, 1), date(2027, 1, 31), ZoneInfo("UTC"))
    """
    start_local: datetime = datetime.combine(from_date, time.min, tzinfo=zone)
    end_local: datetime = datetime.combine(to_date + timedelta(days=1), time.min, tzinfo=zone)

    return start_local.astimezone(UTC), end_local.astimezone(UTC)


def calculate_percent(numerator: int | Decimal, denominator: int | Decimal) -> float | None:
    """
    Считает процент с банковским округлением до двух знаков.

    Args:
        numerator: Числитель.
        denominator: Знаменатель.

    Returns:
        float | None: Процент или `None`, если знаменатель равен нулю.

    Notes:
        Используется для заполняемости, посещаемости, конверсии и прогресса.

    Examples:
        >>> calculate_percent(1, 4)
        25.0
    """

    if denominator == 0:
        return None

    value: Decimal = (Decimal(numerator) * HUNDRED / Decimal(denominator)).quantize(
        PERCENT_QUANT,
        rounding=ROUND_HALF_EVEN,
    )

    return float(value)


def calculate_average(values: Iterable[int | Decimal]) -> float | None:
    """
    Вычисляет среднее арифметическое с округлением до двух знаков.

    Args:
        values: Последовательность чисел.

    Returns:
        float | None: Среднее или `None` для пустой последовательности.

    Notes:
        Использует `Decimal` и банковское округление `ROUND_HALF_EVEN`.

    Examples:
        >>> calculate_average([5, 4])
        4.5
    """
    items: list[Decimal] = [Decimal(value) for value in values]

    if not items:
        return None

    average: Decimal = (sum(items) / Decimal(len(items))).quantize(PERCENT_QUANT, rounding=ROUND_HALF_EVEN)

    return float(average)


def round_metric(value: Decimal | float | int | None) -> float | None:
    """
    Округляет числовую метрику до двух знаков банковским способом.

    Args:
        value: Числовое значение или `None`.

    Returns:
        float | None: Округлённое значение или `None`.

    Notes:
        Применяется к средним, возвращаемым агрегатными SQL-запросами.

    Examples:
        >>> round_metric(Decimal("4.333333"))
        4.33
    """

    if value is None:
        return None

    rounded: Decimal = Decimal(str(value)).quantize(PERCENT_QUANT, rounding=ROUND_HALF_EVEN)

    return float(rounded)


def calculate_hours(seconds: int) -> float:
    """
    Переводит секунды в часы с округлением до двух знаков.

    Args:
        seconds: Длительность в секундах.

    Returns:
        float: Длительность в часах.

    Notes:
        Используется нагрузкой преподавателя по проведённым занятиям.

    Examples:
        >>> calculate_hours(5400)
        1.5
    """
    hours: Decimal = (Decimal(seconds) / Decimal(3600)).quantize(HOURS_QUANT, rounding=ROUND_HALF_EVEN)

    return float(hours)


__all__ = [
    "calculate_average",
    "calculate_hours",
    "calculate_percent",
    "period_bounds_utc",
    "raise_invalid_query",
    "resolve_analytics_timezone",
    "round_metric",
    "validate_analytics_dates",
]
