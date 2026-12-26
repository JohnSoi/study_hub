"""
Сервис отчёта по преподавателю модуля analytics.
"""

from datetime import date
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.compensation import AccrualStatus, PayrollAccrual, RecipientType
from app.modules.feedback import TeacherRating
from app.modules.groups import GroupTeacher
from app.modules.identity import User

from .access import get_analytics_teacher, get_teacher_default_timezone
from .branch_services import build_period_info
from .metrics import LessonScope, aggregate_attendance_stats, count_lessons_by_scope, sum_held_teaching_seconds
from .schemas import (
    AnalyticsPeriodInfo,
    AttendanceStats,
    TeacherAccrualSummary,
    TeacherAnalyticsResponse,
)
from .utils import (
    calculate_hours,
    period_bounds_utc,
    resolve_analytics_timezone,
    round_metric,
    validate_analytics_dates,
)


async def count_teacher_active_groups(session: AsyncSession, teacher_id: UUID) -> int:
    """
    Считает группы с активным назначением преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        int: Количество групп с незавершённым назначением (`unassigned_at IS NULL`).

    Notes:
        Используется в отчёте преподавателя для показателя нагрузки по группам.

    Examples:
        >>> groups = await count_teacher_active_groups(session, teacher_id)
    """
    statement: Any = select(func.count(func.distinct(GroupTeacher.group_id))).where(
        GroupTeacher.teacher_id == teacher_id,
        GroupTeacher.unassigned_at.is_(None),
    )
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def build_teacher_accruals(
    session: AsyncSession,
    teacher_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> tuple[int, int, list[TeacherAccrualSummary]]:
    """
    Агрегирует не сторнированные начисления преподавателя за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        tuple[int, int, list[TeacherAccrualSummary]]: Общее количество начислений,
        общая сумма и разрез по валютам.

    Notes:
        Начисления в статусе `reversed` исключаются; разрез по валютам
        упорядочен по коду валюты.

    Examples:
        >>> count, total, by_currency = await build_teacher_accruals(
        ...     session, teacher_id, start_utc, end_utc
        ... )
    """
    statement: Any = (
        select(
            PayrollAccrual.currency,
            func.count(PayrollAccrual.id),
            func.coalesce(func.sum(PayrollAccrual.amount_minor), 0),
        )
        .where(
            PayrollAccrual.recipient_type == RecipientType.TEACHER.value,
            PayrollAccrual.recipient_id == teacher_id,
            PayrollAccrual.status != AccrualStatus.REVERSED.value,
            PayrollAccrual.created_at >= start_utc,
            PayrollAccrual.created_at < end_utc,
        )
        .group_by(PayrollAccrual.currency)
        .order_by(PayrollAccrual.currency)
    )
    result: Any = await session.execute(statement)
    summaries: list[TeacherAccrualSummary] = []
    total_count: int = 0
    total_amount: int = 0

    for row in result.all():
        count: int = int(row[1])
        amount: int = int(row[2])
        total_count += count
        total_amount += amount
        summaries.append(
            TeacherAccrualSummary(
                currency=str(row[0]),
                amount_minor=amount,
                count=count,
            )
        )

    return total_count, total_amount, summaries


async def build_teacher_rating(
    session: AsyncSession,
    teacher_id: UUID,
) -> tuple[float | None, int]:
    """
    Считает среднюю оценку преподавателя и количество оценок.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        tuple[float | None, int]: Средняя оценка (или `None`) и количество оценок.

    Notes:
        Используются все актуальные оценки преподавателя без ограничения периодом;
        авторы оценок и тексты комментариев не раскрываются.

    Examples:
        >>> average, count = await build_teacher_rating(session, teacher_id)
    """
    statement: Any = select(
        func.count(TeacherRating.id),
        func.avg(TeacherRating.rating),
    ).where(TeacherRating.teacher_id == teacher_id)
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return round_metric(row[1]), int(row[0])


async def get_teacher_analytics(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
    from_date: date,
    to_date: date,
    timezone_name: str | None = None,
) -> TeacherAnalyticsResponse:
    """
    Возвращает отчёт по преподавателю за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор, завуч своей области или сам преподаватель.
        teacher_id: UUID преподавателя.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        timezone_name: Необязательный часовой пояс IANA (по умолчанию часовой
            пояс филиала первой группы преподавателя или `UTC`).

    Returns:
        TeacherAnalyticsResponse: Нагрузка, посещаемость, начисления и оценки
        преподавателя.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать отчёт преподавателя.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Преподаватель видит только себя; завуч — преподавателей своих групп;
        директор — преподавателей видимых филиалов.

    Examples:
        >>> report = await get_teacher_analytics(
        ...     session, actor, teacher_id, date(2027, 1, 1), date(2027, 1, 31)
        ... )
    """
    teacher: User = await get_analytics_teacher(session, actor, teacher_id)
    default_tz: str = await get_teacher_default_timezone(session, teacher.id)
    zone: ZoneInfo = resolve_analytics_timezone(timezone_name, default_tz)
    validate_analytics_dates(from_date, to_date, zone)
    start_utc, end_utc = period_bounds_utc(from_date, to_date, zone)
    lessons_total, lessons_held = await count_lessons_by_scope(
        session,
        LessonScope.TEACHER,
        teacher.id,
        start_utc,
        end_utc,
    )
    held_seconds: int = await sum_held_teaching_seconds(session, teacher.id, start_utc, end_utc)
    active_groups_total: int = await count_teacher_active_groups(session, teacher.id)
    attendance: AttendanceStats = await aggregate_attendance_stats(
        session,
        LessonScope.TEACHER,
        teacher.id,
        start_utc,
        end_utc,
    )
    accruals_count, accruals_total_minor, accruals_by_currency = await build_teacher_accruals(
        session,
        teacher.id,
        start_utc,
        end_utc,
    )
    rating_average, ratings_count = await build_teacher_rating(session, teacher.id)
    period: AnalyticsPeriodInfo = build_period_info(from_date, to_date, zone)

    return TeacherAnalyticsResponse(
        teacher_id=teacher.id,
        period=period,
        lessons_total=lessons_total,
        lessons_held=lessons_held,
        teaching_hours=calculate_hours(held_seconds),
        active_groups_total=active_groups_total,
        attendance=attendance,
        accruals_count=accruals_count,
        accruals_total_minor=accruals_total_minor,
        accruals_by_currency=accruals_by_currency,
        rating_average=rating_average,
        ratings_count=ratings_count,
    )


__all__ = [
    "build_teacher_accruals",
    "build_teacher_rating",
    "count_teacher_active_groups",
    "get_teacher_analytics",
]
