"""
Сервисы отчёта по группе модуля analytics.
"""

from datetime import date
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.attendance import Attendance, MakeupBooking, MakeupStatus
from app.modules.catalog import CoursePlanItem
from app.modules.groups import Group, GroupStatus
from app.modules.identity import User
from app.modules.learning import Assignment, Quiz, QuizAttempt, QuizAttemptStatus, Submission
from app.modules.schedule import Lesson, LessonStatus

from .access import get_analytics_group, get_branch_timezone_for_group
from .branch_services import build_period_info
from .metrics import LessonScope, aggregate_attendance_stats, count_lessons_by_scope
from .schemas import (
    AssignmentStats,
    AttendanceStats,
    GroupAnalyticsResponse,
    MakeupStats,
    PlanProgressStats,
    QuizStats,
)
from .utils import (
    calculate_percent,
    period_bounds_utc,
    resolve_analytics_timezone,
    round_metric,
    validate_analytics_dates,
)


async def build_plan_progress(session: AsyncSession, group: Group) -> PlanProgressStats:
    """
    Считает прогресс группы по темам учебного плана.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: ORM-модель группы.

    Returns:
        PlanProgressStats: Всего тем, пройдено тем и процент выполнения.

    Notes:
        Тема считается пройденной при наличии хотя бы одного занятия группы в
        статусе `held` с этой темой; прогресс считается за всю историю группы.

    Examples:
        >>> progress = await build_plan_progress(session, group)
    """
    total_stmt: Any = (
        select(func.count()).select_from(CoursePlanItem).where(CoursePlanItem.course_id == group.course_id)
    )
    total_result: Any = await session.execute(total_stmt)
    completed_stmt: Any = select(func.count(func.distinct(Lesson.plan_item_id))).where(
        Lesson.group_id == group.id,
        Lesson.status == LessonStatus.HELD.value,
    )
    completed_result: Any = await session.execute(completed_stmt)
    total: int = int(total_result.scalar_one())
    completed: int = int(completed_result.scalar_one())

    return PlanProgressStats(
        plan_items_total=total,
        topics_completed=completed,
        completion_percent=calculate_percent(completed, total),
    )


async def build_group_assignments(
    session: AsyncSession,
    group_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> AssignmentStats:
    """
    Считает статистику заданий и сдач группы за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        AssignmentStats: Количество заданий, сдач, оценок, просрочек и средний балл.

    Notes:
        Средний процент считается только по оценённым сдачам, отправленным в
        периоде.

    Examples:
        >>> stats = await build_group_assignments(session, group_id, start_utc, end_utc)
    """
    assignments_stmt: Any = select(func.count()).select_from(Assignment).where(Assignment.group_id == group_id)
    assignments_result: Any = await session.execute(assignments_stmt)
    graded_expr: Any = func.coalesce(
        func.sum(case((Submission.score.is_not(None), 1), else_=0)),
        0,
    )
    late_expr: Any = func.coalesce(
        func.sum(case((Submission.is_late.is_(True), 1), else_=0)),
        0,
    )
    score_percent_expr: Any = Submission.score * 100.0 / Assignment.max_score
    submissions_stmt: Any = (
        select(
            func.count(Submission.id),
            graded_expr,
            late_expr,
            func.avg(score_percent_expr),
        )
        .select_from(Submission)
        .join(Assignment, Assignment.id == Submission.assignment_id)
        .where(
            Assignment.group_id == group_id,
            Submission.submitted_at >= start_utc,
            Submission.submitted_at < end_utc,
        )
    )
    submissions_result: Any = await session.execute(submissions_stmt)
    row: Any = submissions_result.one()

    return AssignmentStats(
        assignments_total=int(assignments_result.scalar_one()),
        submissions_total=int(row[0]),
        graded_total=int(row[1]),
        late_total=int(row[2]),
        average_score_percent=round_metric(row[3]),
    )


async def build_group_quizzes(
    session: AsyncSession,
    group_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> QuizStats:
    """
    Считает статистику попыток тестов группы за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        QuizStats: Попытки, завершённые, успешные и средний процент.

    Notes:
        Средний процент считается по завершённым попыткам с заполненным
        `score_percent`.

    Examples:
        >>> stats = await build_group_quizzes(session, group_id, start_utc, end_utc)
    """
    completed_expr: Any = func.coalesce(
        func.sum(case((QuizAttempt.status == QuizAttemptStatus.COMPLETED.value, 1), else_=0)),
        0,
    )
    passed_expr: Any = func.coalesce(
        func.sum(case((QuizAttempt.passed.is_(True), 1), else_=0)),
        0,
    )
    statement: Any = (
        select(
            func.count(QuizAttempt.id),
            completed_expr,
            passed_expr,
            func.avg(QuizAttempt.score_percent),
        )
        .join(Quiz, Quiz.id == QuizAttempt.quiz_id)
        .where(
            Quiz.group_id == group_id,
            QuizAttempt.started_at >= start_utc,
            QuizAttempt.started_at < end_utc,
        )
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return QuizStats(
        attempts_total=int(row[0]),
        completed_total=int(row[1]),
        passed_total=int(row[2]),
        average_score_percent=round_metric(row[3]),
    )


async def build_group_makeups(
    session: AsyncSession,
    group_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> MakeupStats:
    """
    Считает статистику отработок по пропускам группы за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        MakeupStats: Всего записей и распределение по статусам.

    Notes:
        Учитываются записи на отработку, созданные в периоде, по пропускам
        занятий этой группы.

    Examples:
        >>> stats = await build_group_makeups(session, group_id, start_utc, end_utc)
    """
    statement: Any = (
        select(MakeupBooking.status, func.count())
        .join(Attendance, Attendance.id == MakeupBooking.missed_attendance_id)
        .join(Lesson, Lesson.id == Attendance.lesson_id)
        .where(
            Lesson.group_id == group_id,
            MakeupBooking.created_at >= start_utc,
            MakeupBooking.created_at < end_utc,
        )
        .group_by(MakeupBooking.status)
    )
    result: Any = await session.execute(statement)
    counts: dict[str, int] = {str(row[0]): int(row[1]) for row in result.all()}
    total: int = sum(counts.values())

    return MakeupStats(
        total=total,
        booked=counts.get(MakeupStatus.BOOKED.value, 0),
        attended=counts.get(MakeupStatus.ATTENDED.value, 0),
        missed=counts.get(MakeupStatus.MISSED.value, 0),
        cancelled=counts.get(MakeupStatus.CANCELLED.value, 0),
    )


async def get_group_analytics(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    from_date: date,
    to_date: date,
    timezone_name: str | None = None,
) -> GroupAnalyticsResponse:
    """
    Возвращает отчёт по группе за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор, завуч или преподаватель группы.
        group_id: UUID группы.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        timezone_name: Необязательный часовой пояс IANA (по умолчанию филиала).

    Returns:
        GroupAnalyticsResponse: Отчёт по группе.

    Raises:
        NotFoundError: Если группа не найдена или вне видимой области.
        ForbiddenError: Если роль не может просматривать отчёт группы.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Отчёт доступен в пределах видимости группы; менеджер, студент и родитель
        получают `403`.

    Examples:
        >>> report = await get_group_analytics(session, actor, group_id, date(2027, 1, 1), date(2027, 1, 31))
    """
    group: Group = await get_analytics_group(session, actor, group_id)
    default_tz: str = await get_branch_timezone_for_group(session, group.id)
    zone: ZoneInfo = resolve_analytics_timezone(timezone_name, default_tz)
    validate_analytics_dates(from_date, to_date, zone)
    start_utc, end_utc = period_bounds_utc(from_date, to_date, zone)
    plan_progress: PlanProgressStats = await build_plan_progress(session, group)
    attendance: AttendanceStats = await aggregate_attendance_stats(
        session,
        LessonScope.GROUP,
        group.id,
        start_utc,
        end_utc,
    )
    assignments: AssignmentStats = await build_group_assignments(session, group.id, start_utc, end_utc)
    quizzes: QuizStats = await build_group_quizzes(session, group.id, start_utc, end_utc)
    makeups: MakeupStats = await build_group_makeups(session, group.id, start_utc, end_utc)
    lessons_total, lessons_held = await count_lessons_by_scope(
        session,
        LessonScope.GROUP,
        group.id,
        start_utc,
        end_utc,
    )

    return GroupAnalyticsResponse(
        group_id=group.id,
        course_id=group.course_id,
        branch_id=group.branch_id,
        title=group.title,
        status=GroupStatus(group.status),
        period=build_period_info(from_date, to_date, zone),
        plan_progress=plan_progress,
        attendance=attendance,
        assignments=assignments,
        quizzes=quizzes,
        makeups=makeups,
        lessons_total=lessons_total,
        lessons_held=lessons_held,
    )


__all__ = [
    "build_group_assignments",
    "build_group_makeups",
    "build_group_quizzes",
    "build_plan_progress",
    "get_group_analytics",
]
