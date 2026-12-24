"""
Вспомогательные функции модуля schedule: время, часовые пояса и iCal.
"""

from collections.abc import Sequence
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

from app.core import ConflictError, LessonFormat, UnprocessableError, validate_url
from app.modules.groups.models import GroupScheduleSlot

from .consts import (
    CALENDAR_FEED_HISTORY_END,
    CALENDAR_FEED_HISTORY_START,
    CALENDAR_FEED_UID_DOMAIN,
    MAX_GENERATION_SEARCH_DAYS,
)
from .schemas import CalendarEventResponse
from .types import LessonStatus


def normalize_utc(value: datetime) -> datetime:
    """
    Приводит дату и время к часовому поясу UTC.

    Args:
        value: Дата и время с часовым поясом или без него.

    Returns:
        datetime: Осознанное время в UTC.

    Notes:
        Наивные значения трактуются как UTC; используется для API-времени
        и записей истории переносов.

    Examples:
        >>> normalize_utc(datetime(2027, 1, 10, 18, 0)).isoformat()
        '2027-01-10T18:00:00+00:00'
    """

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def validate_timezone_name(value: str) -> str:
    """
    Проверяет имя часового пояса IANA для календаря.

    Args:
        value: Строка часового пояса (например, `Europe/Moscow`).

    Returns:
        str: Очищенное имя часового пояса.

    Raises:
        UnprocessableError: Если часовой пояс неизвестен.

    Notes:
        Используется при запросе календаря и генерации iCal-подписки.

    Examples:
        >>> validate_timezone_name("UTC")
        'UTC'
    """
    cleaned: str = value.strip()

    try:
        ZoneInfo(cleaned)
    except (KeyError, ValueError):
        raise UnprocessableError("Некорректный часовой пояс.", code="invalid_timezone") from None

    return cleaned


def parse_calendar_range(from_date: date, to_date: date, timezone_name: str) -> tuple[datetime, datetime]:
    """
    Преобразует локальный диапазон дат календаря в границы UTC.

    Args:
        from_date: Начальная локальная дата (включительно).
        to_date: Конечная локальная дата (включительно).
        timezone_name: Часовой пояс IANA для интерпретации дат.

    Returns:
        tuple[datetime, datetime]: Начало первого дня и начало дня после
        последнего в UTC.

    Raises:
        UnprocessableError: Если дата начала позже окончания или пояс неверен.

    Notes:
        Диапазон используется для фильтрации занятий, пересекающих границы
        локальных суток.

    Examples:
        >>> start, end = parse_calendar_range(date(2027, 1, 1), date(2027, 1, 1), "UTC")
    """

    if from_date > to_date:
        raise UnprocessableError("Дата начала не может быть позже даты окончания.", code="invalid_date_range")

    zone_name: str = validate_timezone_name(timezone_name)
    zone: ZoneInfo = ZoneInfo(zone_name)
    start_local: datetime = datetime.combine(from_date, time.min, tzinfo=zone)
    end_local: datetime = datetime.combine(to_date + timedelta(days=1), time.min, tzinfo=zone)

    return start_local.astimezone(UTC), end_local.astimezone(UTC)


def ensure_future_moment(value: datetime, *, code: str = "lesson_time_in_past") -> datetime:
    """
    Проверяет, что время находится в будущем, и возвращает его в UTC.

    Args:
        value: Проверяемое время.
        code: Код ошибки при нарушении условия.

    Returns:
        datetime: Время в UTC.

    Raises:
        UnprocessableError: Если время не позже текущего момента.

    Notes:
        Используется при переносе занятия и создании запроса студента.

    Examples:
        >>> ensure_future_moment(datetime.now(UTC) + timedelta(hours=1))
    """
    moment: datetime = normalize_utc(value)

    if moment <= datetime.now(UTC):
        raise UnprocessableError("Время занятия должно быть в будущем.", code=code)

    return moment


def iter_schedule_moments(
    start_date: date,
    slots: Sequence[GroupScheduleSlot],
    count: int,
    timezone_name: str,
) -> list[tuple[GroupScheduleSlot, datetime, datetime]]:
    """
    Вычисляет моменты занятий по шаблону расписания в часовом поясе филиала.

    Args:
        start_date: Плановая дата старта группы (локальная).
        slots: Слоты еженедельного шаблона расписания.
        count: Количество занятий (тем плана).
        timezone_name: Часовой пояс филиала IANA.

    Returns:
        list[tuple[GroupScheduleSlot, datetime, datetime]]: Пары «слот, начало UTC,
        окончание UTC» в хронологическом порядке.

    Raises:
        ConflictError: Если слоты расписания отсутствуют.
        UnprocessableError: Если не удалось подобрать даты в пределах лимита.

    Notes:
        Учитывает переход на летнее время через `ZoneInfo`: локальное время
        слота трактуется в поясе филиала и переводится в UTC.

    Examples:
        >>> moments = iter_schedule_moments(date(2027, 1, 10), slots, 2, "Europe/Moscow")
    """

    if not slots or count <= 0:
        raise ConflictError("Для генерации занятий нужен шаблон расписания.", code="group_schedule_required")

    zone: ZoneInfo = ZoneInfo(validate_timezone_name(timezone_name))
    sorted_slots: list[GroupScheduleSlot] = sorted(
        slots,
        key=lambda item: (item.weekday, item.starts_local_time),
    )
    moments: list[tuple[GroupScheduleSlot, datetime, datetime]] = []
    current_date: date = start_date
    days_checked: int = 0

    while len(moments) < count and days_checked <= MAX_GENERATION_SEARCH_DAYS:
        weekday: int = current_date.isoweekday()
        day_slots: list[GroupScheduleSlot] = [slot for slot in sorted_slots if slot.weekday == weekday]

        for slot in day_slots:
            if len(moments) >= count:
                break

            local_start: datetime = datetime.combine(current_date, slot.starts_local_time, tzinfo=zone)
            local_end: datetime = local_start + timedelta(minutes=slot.duration_minutes)
            moments.append((slot, local_start.astimezone(UTC), local_end.astimezone(UTC)))

        current_date = current_date + timedelta(days=1)
        days_checked += 1

    if len(moments) < count:
        raise UnprocessableError(
            "Не удалось сгенерировать расписание на весь план курса.",
            code="schedule_generation_limit_exceeded",
        )

    return moments


def build_ical_feed(events: Sequence[CalendarEventResponse], calendar_name: str) -> bytes:
    """
    Собирает iCalendar-файл из элементов календаря.

    Args:
        events: Элементы календаря (занятия) в упорядоченном виде.
        calendar_name: Человекочитаемое имя календаря.

    Returns:
        bytes: Содержимое `.ics` в кодировке UTF-8.

    Raises:
        ValueError: Не выбрасывает явно; ошибки сериализации icalendar
            пробрасываются вызывающим кодом.

    Notes:
        Время событий передаётся в UTC; отменённые занятия помечаются
        `STATUS:CANCELLED`, перенесённые получают `SEQUENCE:1`.

    Examples:
        >>> payload = build_ical_feed(events, "StudyHub")
        >>> payload.startswith(b"BEGIN:VCALENDAR")
        True
    """

    calendar_obj: Any = Calendar()
    calendar_obj.add("prodid", "-//StudyHub//Calendar//RU")
    calendar_obj.add("version", "2.0")
    calendar_obj.add("calscale", "GREGORIAN")
    calendar_obj.add("x-wr-calname", calendar_name)
    stamp: datetime = datetime.now(UTC)

    for item in events:
        event_obj: Any = Event()
        event_obj.add("uid", f"{item.id}@{CALENDAR_FEED_UID_DOMAIN}")
        event_obj.add("dtstamp", stamp)
        event_obj.add("dtstart", item.starts_at.astimezone(UTC))
        event_obj.add("dtend", item.ends_at.astimezone(UTC))
        event_obj.add("summary", f"{item.topic_title} — {item.group_title}")
        location: str = item.branch_name

        if item.location:
            location = f"{location}, {item.location}"

        event_obj.add("location", location)
        description_parts: list[str] = [f"Курс: {item.course_title}", f"Группа: {item.group_title}"]

        if item.meeting_url:
            description_parts.append(f"Ссылка: {item.meeting_url}")

        if item.cancellation_reason:
            description_parts.append(f"Причина отмены: {item.cancellation_reason}")

        event_obj.add("description", "\n".join(description_parts))

        if item.status == LessonStatus.CANCELLED_BY_SCHOOL or item.status == LessonStatus.CANCELLED_BY_TEACHER:
            event_obj.add("status", "CANCELLED")
        else:
            event_obj.add("status", "CONFIRMED")

        event_obj.add("sequence", 1 if item.is_rescheduled else 0)
        calendar_obj.add_component(event_obj)

    payload: bytes = bytes(calendar_obj.to_ical())

    return payload


def resolve_replacement_duration(payload_duration: int | None, course_duration: int) -> int:
    """
    Выбирает длительность отдельного занятия.

    Args:
        payload_duration: Длительность из запроса или `None`.
        course_duration: Длительность занятия курса по умолчанию.

    Returns:
        int: Итоговая длительность в минутах.

    Notes:
        Явное значение из запроса имеет приоритет над настройкой курса.

    Examples:
        >>> resolve_replacement_duration(None, 60)
        60
    """

    if payload_duration is not None:
        return payload_duration

    return course_duration


def resolve_replacement_format(
    payload_format: LessonFormat | None,
    slot: GroupScheduleSlot | None,
    is_online_course: bool,
) -> str:
    """
    Выбирает формат отдельного занятия.

    Args:
        payload_format: Формат из запроса или `None`.
        slot: Первый слот шаблона расписания или `None`.
        is_online_course: Признак онлайн-курса.

    Returns:
        str: Значение формата (`offline` или `online`).

    Notes:
        Приоритет: запрос → шаблон расписания → формат курса.

    Examples:
        >>> resolve_replacement_format(None, slot, False)
        'offline'
    """

    if payload_format is not None:
        return payload_format.value

    if slot is not None:
        return slot.format

    if is_online_course:
        return LessonFormat.ONLINE.value

    return LessonFormat.OFFLINE.value


def resolve_replacement_location(payload_location: str | None, slot: GroupScheduleSlot | None) -> str | None:
    """
    Выбирает аудиторию или место отдельного занятия.

    Args:
        payload_location: Локация из запроса или `None`.
        slot: Первый слот шаблона расписания или `None`.

    Returns:
        str | None: Локация занятия или `None`.

    Notes:
        При отсутствии значения в запросе берётся локация слота шаблона.

    Examples:
        >>> resolve_replacement_location(None, None) is None
        True
    """

    if payload_location is not None:
        return payload_location

    if slot is not None:
        return slot.location

    return None


def resolve_replacement_meeting_url(payload_url: str | None, slot: GroupScheduleSlot | None) -> str | None:
    """
    Выбирает и проверяет онлайн-ссылку отдельного занятия.

    Args:
        payload_url: Ссылка из запроса или `None`.
        slot: Первый слот шаблона расписания или `None`.

    Returns:
        str | None: Проверенный URL или `None`.

    Raises:
        InvalidUrlError: Если переданная в запросе ссылка не прошла валидацию.

    Notes:
        В запросе URL валидируется; из шаблона берётся уже проверенная ссылка.

    Examples:
        >>> resolve_replacement_meeting_url(None, None) is None
        True
    """

    if payload_url is not None:
        return validate_url(payload_url)

    if slot is not None:
        return slot.meeting_url

    return None


def calendar_feed_bounds() -> tuple[datetime, datetime]:
    """
    Возвращает широкий временной диапазон для iCal-подписки.

    Returns:
        tuple[datetime, datetime]: Границы от 1970 до 2100 года в UTC.

    Notes:
        Подписка отдаёт все занятия пользователя без интерактивных фильтров
        дат, поэтому диапазон заведомо покрывает учебные периоды.

    Examples:
        >>> start, end = calendar_feed_bounds()
    """

    return (
        datetime(CALENDAR_FEED_HISTORY_START, 1, 1, tzinfo=UTC),
        datetime(CALENDAR_FEED_HISTORY_END, 1, 1, tzinfo=UTC),
    )


__all__ = [
    "build_ical_feed",
    "calendar_feed_bounds",
    "ensure_future_moment",
    "iter_schedule_moments",
    "normalize_utc",
    "parse_calendar_range",
    "resolve_replacement_duration",
    "resolve_replacement_format",
    "resolve_replacement_location",
    "resolve_replacement_meeting_url",
    "validate_timezone_name",
]
