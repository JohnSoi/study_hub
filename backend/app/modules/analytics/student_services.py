"""
Сервис отчёта по студенту модуля analytics.
"""

from datetime import date
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.billing import (
    SubscriptionResponse,
    SubscriptionStatus,
    list_student_subscriptions,
)
from app.modules.feedback import TeacherRating
from app.modules.groups import Group, GroupStudent, GroupStudentStatus
from app.modules.identity import User
from app.modules.learning import Assignment, QuizAttempt, QuizAttemptStatus, Submission

from .access import get_analytics_student, get_student_default_timezone
from .branch_services import build_period_info
from .metrics import LessonScope, aggregate_attendance_stats
from .schemas import (
    AnalyticsPeriodInfo,
    AttendanceStats,
    QuizStats,
    StudentAnalyticsResponse,
    StudentEnrollmentItem,
    StudentRatingStats,
    SubmissionStats,
)
from .utils import (
    period_bounds_utc,
    resolve_analytics_timezone,
    round_metric,
    validate_analytics_dates,
)


async def build_student_submissions(
    session: AsyncSession,
    student_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> SubmissionStats:
    """
    Считает статистику сдач заданий студента за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        SubmissionStats: Количество сдач, оценённых, просроченных и средний процент.

    Notes:
        Средний процент считается только по оценённым сдачам, отправленным в
        периоде: `score / max_score * 100`.

    Examples:
        >>> stats = await build_student_submissions(session, student_id, start_utc, end_utc)
    """
    graded_expr: Any = func.coalesce(
        func.sum(case((Submission.score.is_not(None), 1), else_=0)),
        0,
    )
    late_expr: Any = func.coalesce(
        func.sum(case((Submission.is_late.is_(True), 1), else_=0)),
        0,
    )
    score_percent_expr: Any = Submission.score * 100.0 / Assignment.max_score
    statement: Any = (
        select(
            func.count(Submission.id),
            graded_expr,
            late_expr,
            func.avg(score_percent_expr),
        )
        .select_from(Submission)
        .join(Assignment, Assignment.id == Submission.assignment_id)
        .where(
            Submission.student_id == student_id,
            Submission.submitted_at >= start_utc,
            Submission.submitted_at < end_utc,
        )
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return SubmissionStats(
        submissions_total=int(row[0]),
        graded_total=int(row[1]),
        late_total=int(row[2]),
        average_score_percent=round_metric(row[3]),
    )


async def build_student_quizzes(
    session: AsyncSession,
    student_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> QuizStats:
    """
    Считает статистику попыток тестов студента за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        QuizStats: Количество попыток, завершённых, успешных и средний процент.

    Notes:
        Истёкшие и незавершённые попытки входят только в общее количество.

    Examples:
        >>> stats = await build_student_quizzes(session, student_id, start_utc, end_utc)
    """
    completed_expr: Any = func.coalesce(
        func.sum(case((QuizAttempt.status == QuizAttemptStatus.COMPLETED.value, 1), else_=0)),
        0,
    )
    passed_expr: Any = func.coalesce(
        func.sum(case((QuizAttempt.passed.is_(True), 1), else_=0)),
        0,
    )
    statement: Any = select(
        func.count(QuizAttempt.id),
        completed_expr,
        passed_expr,
        func.avg(QuizAttempt.score_percent),
    ).where(
        QuizAttempt.student_id == student_id,
        QuizAttempt.started_at >= start_utc,
        QuizAttempt.started_at < end_utc,
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return QuizStats(
        attempts_total=int(row[0]),
        completed_total=int(row[1]),
        passed_total=int(row[2]),
        average_score_percent=round_metric(row[3]),
    )


async def build_student_ratings(
    session: AsyncSession,
    student_id: UUID,
    start_utc: Any,
    end_utc: Any,
) -> StudentRatingStats:
    """
    Считает оценки преподавателей, выставленные студентом за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        StudentRatingStats: Количество оценок и средняя выставленная оценка.

    Notes:
        Учитываются оценки, созданные или изменённые в периоде (`updated_at`);
        комментарии не раскрываются.

    Examples:
        >>> stats = await build_student_ratings(session, student_id, start_utc, end_utc)
    """
    statement: Any = select(
        func.count(TeacherRating.id),
        func.avg(TeacherRating.rating),
    ).where(
        TeacherRating.student_id == student_id,
        TeacherRating.updated_at >= start_utc,
        TeacherRating.updated_at < end_utc,
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return StudentRatingStats(
        ratings_given_count=int(row[0]),
        average_rating_given=round_metric(row[1]),
    )


async def build_student_group_history(
    session: AsyncSession,
    student_id: UUID,
) -> list[StudentEnrollmentItem]:
    """
    Загружает историю записей студента в группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        list[StudentEnrollmentItem]: Все записи студента от новых к старым.

    Notes:
        Включает активные, переведённые и исключённые записи; используется для
        отображения истории переводов.

    Examples:
        >>> history = await build_student_group_history(session, student_id)
    """
    statement: Any = (
        select(
            GroupStudent.group_id,
            Group.title,
            Group.course_id,
            GroupStudent.status,
            GroupStudent.joined_at,
            GroupStudent.left_at,
        )
        .join(Group, Group.id == GroupStudent.group_id)
        .where(GroupStudent.student_id == student_id)
        .order_by(GroupStudent.joined_at.desc())
    )
    result: Any = await session.execute(statement)
    items: list[StudentEnrollmentItem] = []

    for row in result.all():
        items.append(
            StudentEnrollmentItem(
                group_id=row[0],
                group_title=row[1],
                course_id=row[2],
                status=GroupStudentStatus(row[3]),
                joined_at=row[4],
                left_at=row[5],
            )
        )

    return items


def summarize_subscriptions(
    subscriptions: list[SubscriptionResponse],
) -> tuple[int, int]:
    """
    Считает активные абонементы и суммарный остаток занятий.

    Args:
        subscriptions: Список абонементов студента.

    Returns:
        tuple[int, int]: Количество активных абонементов и остаток занятий по ним.

    Notes:
        Остаток учитывается только по абонементам в статусе `active`.

    Examples:
        >>> active_count, remaining = summarize_subscriptions(subscriptions)
    """
    active: list[SubscriptionResponse] = [item for item in subscriptions if item.status == SubscriptionStatus.ACTIVE]

    return len(active), sum(item.lessons_remaining for item in active)


async def get_student_analytics(
    session: AsyncSession,
    actor: User,
    student_id: UUID,
    from_date: date,
    to_date: date,
    timezone_name: str | None = None,
) -> StudentAnalyticsResponse:
    """
    Возвращает отчёт по студенту за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор, сам студент или подтверждённый родитель.
        student_id: UUID студента.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        timezone_name: Необязательный часовой пояс IANA (по умолчанию филиала
            активной группы студента или `UTC`).

    Returns:
        StudentAnalyticsResponse: Посещаемость, сдачи, тесты, оценки, абонементы
        и история переводов студента.

    Raises:
        NotFoundError: Если студент не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать отчёт студента.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Преподаватели, завучи и менеджеры получают `403`; студент видит только
        себя, родитель — только подопечных с активной связью.

    Examples:
        >>> report = await get_student_analytics(session, actor, student_id, start, end)
    """
    student: User = await get_analytics_student(session, actor, student_id)
    default_tz: str = await get_student_default_timezone(session, student.id)
    zone: ZoneInfo = resolve_analytics_timezone(timezone_name, default_tz)
    validate_analytics_dates(from_date, to_date, zone)
    start_utc, end_utc = period_bounds_utc(from_date, to_date, zone)
    attendance: AttendanceStats = await aggregate_attendance_stats(
        session,
        LessonScope.STUDENT,
        student.id,
        start_utc,
        end_utc,
    )
    submissions: SubmissionStats = await build_student_submissions(
        session,
        student.id,
        start_utc,
        end_utc,
    )
    quizzes: QuizStats = await build_student_quizzes(session, student.id, start_utc, end_utc)
    ratings: StudentRatingStats = await build_student_ratings(session, student.id, start_utc, end_utc)
    subscriptions: list[SubscriptionResponse] = await list_student_subscriptions(session, actor, student.id)
    active_subscriptions_count, lessons_remaining_total = summarize_subscriptions(subscriptions)
    history: list[StudentEnrollmentItem] = await build_student_group_history(session, student.id)
    period: AnalyticsPeriodInfo = build_period_info(from_date, to_date, zone)

    return StudentAnalyticsResponse(
        student_id=student.id,
        period=period,
        attendance=attendance,
        submissions=submissions,
        quizzes=quizzes,
        ratings=ratings,
        subscriptions=subscriptions,
        active_subscriptions_count=active_subscriptions_count,
        lessons_remaining_total=lessons_remaining_total,
        group_history=history,
        transfers_count=sum(1 for item in history if item.status == GroupStudentStatus.TRANSFERRED),
    )


__all__ = [
    "build_student_group_history",
    "build_student_quizzes",
    "build_student_ratings",
    "build_student_submissions",
    "get_student_analytics",
    "summarize_subscriptions",
]
