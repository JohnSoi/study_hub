"""
Вспомогательные функции модуля attendance: окна правок, идемпотентность и пересечения.
"""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core import ConflictError, UnprocessableError, settings
from app.modules.schedule import Lesson

from .consts import (
    ATTENDANCE_IDEMPOTENCY_KEY_PREFIX,
    IDEMPOTENCY_KEY_PATTERN,
    LESSON_ATTENDANCE_ALLOWED_STATUSES,
)
from .schemas import AttendanceMarkInput


def normalize_utc(value: datetime) -> datetime:
    """
    Приводит дату и время к UTC.

    Args:
        value: Дата и время с поясом или без него.

    Returns:
        datetime: Осознанное время в UTC.

    Notes:
        Наивные значения трактуются как UTC.

    Examples:
        >>> normalize_utc(datetime(2027, 1, 10, 18, 0)).isoformat()
        '2027-01-10T18:00:00+00:00'
    """

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def normalize_idempotency_key(value: str | None) -> str | None:
    """
    Проверяет и нормализует заголовок `Idempotency-Key`.

    Args:
        value: Значение заголовка или `None`.

    Returns:
        str | None: Очищенный ключ или `None`, если заголовок не передан.

    Raises:
        UnprocessableError: Если ключ не соответствует допустимому формату.

    Notes:
        Допустимы латинские буквы, цифры, `.`, `_`, `:` и `-` длиной до 128.

    Examples:
        >>> normalize_idempotency_key("mobile-attempt-1")
        'mobile-attempt-1'
    """

    if value is None:
        return None

    cleaned: str = value.strip()

    if IDEMPOTENCY_KEY_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Некорректный заголовок Idempotency-Key.", code="invalid_idempotency_key")

    return cleaned


def build_attendance_idempotency_key(actor_id: UUID, key_hash: str) -> str:
    """
    Строит Redis-ключ идемпотентности для массовой отметки посещаемости.

    Args:
        actor_id: UUID пользователя, отправившего запрос.
        key_hash: SHA-256-хэш значения `Idempotency-Key`.

    Returns:
        str: Ключ вида `idempotency:attendance:{actor_id}:{hash}`.

    Notes:
        Хэш исключает попадание произвольного пользовательского значения
        в имя ключа Redis.

    Examples:
        >>> build_attendance_idempotency_key(actor_id, "abc")
        'idempotency:attendance:...:abc'
    """

    return f"{ATTENDANCE_IDEMPOTENCY_KEY_PREFIX}{actor_id}:{key_hash}"


def ensure_unique_attendance_items(items: Sequence[AttendanceMarkInput]) -> None:
    """
    Проверяет уникальность студентов в массовом запросе отметок.

    Args:
        items: Список отметок из тела запроса.

    Raises:
        UnprocessableError: Если один студент указан в запросе дважды.

    Notes:
        Защищает от неоднозначного порядка применения отметок в одном запросе.

    Examples:
        >>> ensure_unique_attendance_items(items)
    """
    seen_ids: set[UUID] = set()

    for item in items:
        if item.student_id in seen_ids:
            raise UnprocessableError(
                "Студент указан в запросе отметок несколько раз.",
                code="duplicate_student_rows",
            )

        seen_ids.add(item.student_id)


def ensure_lesson_attendance_allowed(lesson: Lesson) -> None:
    """
    Проверяет, что занятие допускает отметку посещаемости.

    Args:
        lesson: ORM-модель занятия.

    Raises:
        ConflictError: Если занятие отменено школой или преподавателем.

    Notes:
        Отменённые занятия не предполагают отметок посещаемости.

    Examples:
        >>> ensure_lesson_attendance_allowed(lesson)
    """

    if lesson.status not in LESSON_ATTENDANCE_ALLOWED_STATUSES:
        raise ConflictError("Занятие отменено; отметка посещаемости недоступна.", code="lesson_cancelled")


def is_attendance_edit_window_expired(marked_at: datetime, now: datetime | None = None) -> bool:
    """
    Проверяет, истекло ли окно редактирования отметки посещаемости.

    Args:
        marked_at: Время выставления отметки (UTC).
        now: Необязательное текущее время UTC.

    Returns:
        bool: `True`, если с момента отметки прошло больше
        `ATTENDANCE_EDIT_WINDOW_HOURS` часов.

    Notes:
        Граница включительная: ровно через 72 часа правка ещё разрешена.

    Examples:
        >>> is_attendance_edit_window_expired(datetime.now(UTC))
        False
    """
    current_time: datetime = normalize_utc(now) if now is not None else datetime.now(UTC)
    deadline: datetime = normalize_utc(marked_at) + timedelta(hours=settings.attendance_edit_window_hours)

    return current_time > deadline


def intervals_overlap(first_start: datetime, first_end: datetime, second_start: datetime, second_end: datetime) -> bool:
    """
    Проверяет пересечение двух временных интервалов.

    Args:
        first_start: Начало первого интервала.
        first_end: Окончание первого интервала.
        second_start: Начало второго интервала.
        second_end: Окончание второго интервала.

    Returns:
        bool: `True`, если интервалы пересекаются.

    Notes:
        Используется при проверке занятости студента в слотах отработок.

    Examples:
        >>> intervals_overlap(start_a, end_a, start_b, end_b)
        False
    """

    return normalize_utc(first_start) < normalize_utc(second_end) and normalize_utc(first_end) > normalize_utc(
        second_start
    )


def makeup_cancel_deadline(lesson_start: datetime) -> datetime:
    """
    Вычисляет крайний срок отмены записи на отработку.

    Args:
        lesson_start: Время начала целевого занятия (UTC).

    Returns:
        datetime: Момент, не позднее которого отмена ещё разрешена.

    Notes:
        Отступ берётся из `MAKEUP_CANCEL_HOURS`.

    Examples:
        >>> deadline = makeup_cancel_deadline(lesson.starts_at)
    """

    return normalize_utc(lesson_start) - timedelta(hours=settings.makeup_cancel_hours)


def is_makeup_cancel_late(lesson_start: datetime, now: datetime | None = None) -> bool:
    """
    Проверяет, поздно ли отменять запись на отработку.

    Args:
        lesson_start: Время начала целевого занятия (UTC).
        now: Необязательное текущее время UTC.

    Returns:
        bool: `True`, если до начала занятия осталось меньше `MAKEUP_CANCEL_HOURS`.

    Notes:
        Равное граничному значению время отмену ещё разрешает.

    Examples:
        >>> is_makeup_cancel_late(lesson.starts_at)
        False
    """
    current_time: datetime = normalize_utc(now) if now is not None else datetime.now(UTC)

    return current_time > makeup_cancel_deadline(lesson_start)


__all__ = [
    "build_attendance_idempotency_key",
    "ensure_lesson_attendance_allowed",
    "ensure_unique_attendance_items",
    "intervals_overlap",
    "is_attendance_edit_window_expired",
    "is_makeup_cancel_late",
    "makeup_cancel_deadline",
    "normalize_idempotency_key",
    "normalize_utc",
]
