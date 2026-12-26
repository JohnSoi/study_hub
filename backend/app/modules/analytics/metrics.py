"""
Общие агрегирующие запросы модуля analytics по занятиям и посещаемости.
"""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.attendance import Attendance, AttendanceStatus
from app.modules.groups import Group
from app.modules.schedule import Lesson, LessonStatus

from .schemas import AttendanceStats
from .utils import calculate_percent


class LessonScope(StrEnum):
    """
    Область фильтрации занятий и посещаемости в аналитических запросах.

    Notes:
        Позволяет переиспользовать один запрос для филиала, группы,
        преподавателя и студента.

    Examples:
        >>> LessonScope.BRANCH.value
        'branch'
    """

    BRANCH = "branch"
    GROUP = "group"
    TEACHER = "teacher"
    STUDENT = "student"


def apply_lesson_scope(
    statement: Any,
    scope: LessonScope,
    identifier: UUID,
) -> Any:
    """
    Добавляет фильтр области (филиал/группа/преподаватель/студент) к запросу.

    Args:
        statement: SQLAlchemy-запрос с join Lesson и Group.
        scope: Область фильтрации.
        identifier: UUID сущности области.

    Returns:
        Any: Запрос с применённым фильтром.

    Notes:
        Для области `student` требуется отдельный join `Attendance`, применяемый
        вызывающим запросом.

    Examples:
        >>> statement = apply_lesson_scope(statement, LessonScope.GROUP, group_id)
    """

    if scope == LessonScope.BRANCH:
        return statement.where(Group.branch_id == identifier)

    if scope == LessonScope.GROUP:
        return statement.where(Lesson.group_id == identifier)

    if scope == LessonScope.TEACHER:
        return statement.where(Lesson.teacher_id == identifier)

    return statement.where(Attendance.student_id == identifier)


def empty_attendance_stats() -> AttendanceStats:
    """
    Возвращает нулевую статистику посещаемости.

    Returns:
        AttendanceStats: Статистика с нулевыми счётчиками и `null`-процентом.

    Notes:
        Используется для пустых выборок.

    Examples:
        >>> stats = empty_attendance_stats()
        >>> stats.total_marks
        0
    """

    return AttendanceStats(
        total_marks=0,
        present=0,
        late=0,
        absent=0,
        excused=0,
        makeup_attended=0,
        attended=0,
        attendance_rate_percent=None,
    )


async def aggregate_attendance_stats(
    session: AsyncSession,
    scope: LessonScope,
    identifier: UUID,
    start_utc: datetime,
    end_utc: datetime,
) -> AttendanceStats:
    """
    Агрегирует отметки посещаемости по области и периоду.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        scope: Область фильтрации (филиал, группа, преподаватель, студент).
        identifier: UUID сущности области.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        AttendanceStats: Счётчики по статусам и процент посещаемости.

    Notes:
        Отметки фильтруются по времени начала занятия (`lessons.starts_at`),
        попадающему в период; отменённые занятия отметок не имеют.

    Examples:
        >>> stats = await aggregate_attendance_stats(
        ...     session,
        ...     LessonScope.GROUP,
        ...     group_id,
        ...     start_utc,
        ...     end_utc,
        ... )
    """
    statement: Any = (
        select(Attendance.status, func.count())
        .join(Lesson, Lesson.id == Attendance.lesson_id)
        .join(Group, Group.id == Lesson.group_id)
        .where(Lesson.starts_at >= start_utc, Lesson.starts_at < end_utc)
    )
    statement = apply_lesson_scope(statement, scope, identifier)
    statement = statement.group_by(Attendance.status)
    result: Any = await session.execute(statement)
    counts: dict[str, int] = {str(row[0]): int(row[1]) for row in result.all()}

    if not counts:
        return empty_attendance_stats()

    present: int = counts.get(AttendanceStatus.PRESENT.value, 0)
    late: int = counts.get(AttendanceStatus.LATE.value, 0)
    absent: int = counts.get(AttendanceStatus.ABSENT.value, 0)
    excused: int = counts.get(AttendanceStatus.EXCUSED.value, 0)
    makeup_attended: int = counts.get(AttendanceStatus.MAKEUP_ATTENDED.value, 0)
    total: int = present + late + absent + excused + makeup_attended
    attended: int = present + late + makeup_attended

    return AttendanceStats(
        total_marks=total,
        present=present,
        late=late,
        absent=absent,
        excused=excused,
        makeup_attended=makeup_attended,
        attended=attended,
        attendance_rate_percent=calculate_percent(attended, total),
    )


async def count_lessons_by_scope(
    session: AsyncSession,
    scope: LessonScope,
    identifier: UUID,
    start_utc: datetime,
    end_utc: datetime,
) -> tuple[int, int]:
    """
    Считает все и проведённые занятия в области и периоде.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        scope: Область фильтрации (филиал, группа, преподаватель).
        identifier: UUID сущности области.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        tuple[int, int]: Общее число занятий и число занятий в статусе `held`.

    Notes:
        Занятия фильтруются по времени начала; область `student` не
        поддерживается этим запросом.

    Examples:
        >>> total, held = await count_lessons_by_scope(
        ...     session,
        ...     LessonScope.GROUP,
        ...     group_id,
        ...     start_utc,
        ...     end_utc,
        ... )
    """
    statement: Any = (
        select(
            func.count(),
            func.coalesce(func.sum(case((Lesson.status == LessonStatus.HELD.value, 1), else_=0)), 0),
        )
        .select_from(Lesson)
        .join(Group, Group.id == Lesson.group_id)
        .where(Lesson.starts_at >= start_utc, Lesson.starts_at < end_utc)
    )

    if scope == LessonScope.BRANCH:
        statement = statement.where(Group.branch_id == identifier)
    elif scope == LessonScope.GROUP:
        statement = statement.where(Lesson.group_id == identifier)
    else:
        statement = statement.where(Lesson.teacher_id == identifier)

    result: Any = await session.execute(statement)
    row: Any = result.one()

    return int(row[0]), int(row[1])


async def sum_held_teaching_seconds(
    session: AsyncSession,
    teacher_id: UUID,
    start_utc: datetime,
    end_utc: datetime,
) -> int:
    """
    Считает суммарную длительность проведённых занятий преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        int: Суммарная длительность в секундах.

    Notes:
        Учитываются только занятия в статусе `held` с началом в периоде.

    Examples:
        >>> seconds = await sum_held_teaching_seconds(session, teacher_id, start_utc, end_utc)
    """
    duration_seconds: Any = func.extract("epoch", Lesson.ends_at - Lesson.starts_at)
    statement: Any = select(func.coalesce(func.sum(duration_seconds), 0)).where(
        Lesson.teacher_id == teacher_id,
        Lesson.status == LessonStatus.HELD.value,
        Lesson.starts_at >= start_utc,
        Lesson.starts_at < end_utc,
    )
    result: Any = await session.execute(statement)
    value: Any = result.scalar_one()

    return int(Decimal(str(value)))


__all__ = [
    "LessonScope",
    "aggregate_attendance_stats",
    "apply_lesson_scope",
    "count_lessons_by_scope",
    "empty_attendance_stats",
    "sum_held_teaching_seconds",
]
