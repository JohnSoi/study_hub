"""
Сервисы отчёта по филиалу и сводного обзора модуля analytics.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.billing import Invoice, Payment, get_debts_report
from app.modules.crm import Lead, LeadStatus
from app.modules.feedback import TeacherRating
from app.modules.groups import (
    Group,
    GroupStatus,
    GroupStudent,
    GroupStudentStatus,
    GroupTeacher,
)
from app.modules.identity import User
from app.modules.organization import (
    Branch,
    StaffBranchAccess,
    list_visible_branches,
)

from .access import get_analytics_branch
from .consts import DEFAULT_TIMEZONE
from .metrics import LessonScope, aggregate_attendance_stats
from .schemas import (
    AnalyticsPeriodInfo,
    AttendanceStats,
    BranchAnalyticsResponse,
    DebtStats,
    LeadConversionStats,
    OverviewAnalyticsResponse,
    RevenueStats,
)
from .utils import (
    calculate_percent,
    period_bounds_utc,
    resolve_analytics_timezone,
    round_metric,
    validate_analytics_dates,
)

ACTIVE_GROUP_STATUSES: tuple[str, ...] = (GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value)


def build_period_info(from_date: date, to_date: date, zone: ZoneInfo) -> AnalyticsPeriodInfo:
    """
    Собирает DTO параметров периода отчёта.

    Args:
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        zone: Часовой пояс периода.

    Returns:
        AnalyticsPeriodInfo: Параметры периода.

    Notes:
        Используется всеми отчётами analytics.

    Examples:
        >>> info = build_period_info(date(2027, 1, 1), date(2027, 1, 31), ZoneInfo("UTC"))
    """

    return AnalyticsPeriodInfo(from_date=from_date, to_date=to_date, timezone=zone.key)


async def count_branch_groups(session: AsyncSession, branch_id: UUID) -> tuple[int, int, int]:
    """
    Считает группы филиала и суммарную вместимость активных групп.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        tuple[int, int, int]: Всего групп, активных/набирающих групп и их
        суммарная вместимость.

    Notes:
        Активными считаются статусы `recruiting` и `active`.

    Examples:
        >>> total, active, capacity = await count_branch_groups(session, branch_id)
    """
    total_stmt: Any = select(func.count()).select_from(Group).where(Group.branch_id == branch_id)
    total_result: Any = await session.execute(total_stmt)
    active_stmt: Any = select(func.count(), func.coalesce(func.sum(Group.capacity), 0)).where(
        Group.branch_id == branch_id,
        Group.status.in_(ACTIVE_GROUP_STATUSES),
    )
    active_result: Any = await session.execute(active_stmt)
    active_row: Any = active_result.one()

    return int(total_result.scalar_one()), int(active_row[0]), int(active_row[1])


async def count_branch_active_students(session: AsyncSession, branch_id: UUID) -> int:
    """
    Считает уникальных активных студентов в активных группах филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        int: Количество уникальных студентов.

    Notes:
        Учитываются только группы `recruiting`/`active` и записи студентов `active`.

    Examples:
        >>> students = await count_branch_active_students(session, branch_id)
    """
    statement: Any = select(func.count(func.distinct(GroupStudent.student_id))).where(
        GroupStudent.group_id.in_(
            select(Group.id).where(Group.branch_id == branch_id, Group.status.in_(ACTIVE_GROUP_STATUSES))
        ),
        GroupStudent.status == GroupStudentStatus.ACTIVE.value,
    )
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def build_branch_revenue(
    session: AsyncSession,
    branch: Branch,
    start_utc: datetime,
    end_utc: datetime,
) -> RevenueStats:
    """
    Считает выставленные счета и поступления филиала за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: ORM-модель филиала.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        RevenueStats: Суммы счетов, платежей и возвратов в валюте филиала.

    Notes:
        Отрицательные платежи считаются возвратами и вычитаются из итоговых
        поступлений.

    Examples:
        >>> revenue = await build_branch_revenue(session, branch, start_utc, end_utc)
    """
    invoice_stmt: Any = select(
        func.count(),
        func.coalesce(func.sum(Invoice.amount_minor), 0),
    ).where(
        Invoice.branch_id == branch.id,
        Invoice.issued_at >= start_utc,
        Invoice.issued_at < end_utc,
    )
    invoice_result: Any = await session.execute(invoice_stmt)
    invoice_row: Any = invoice_result.one()
    refunds_expr: Any = func.coalesce(
        func.sum(case((Payment.amount_minor < 0, -Payment.amount_minor), else_=0)),
        0,
    )
    payment_stmt: Any = (
        select(
            func.count(Payment.id),
            func.coalesce(func.sum(Payment.amount_minor), 0),
            refunds_expr,
        )
        .join(Invoice, Invoice.id == Payment.invoice_id)
        .where(
            Invoice.branch_id == branch.id,
            Payment.paid_at >= start_utc,
            Payment.paid_at < end_utc,
        )
    )
    payment_result: Any = await session.execute(payment_stmt)
    payment_row: Any = payment_result.one()

    return RevenueStats(
        currency=branch.currency,
        invoiced_minor=int(invoice_row[1]),
        invoices_count=int(invoice_row[0]),
        payments_minor=int(payment_row[1]),
        payments_count=int(payment_row[0]),
        refunds_minor=int(payment_row[2]),
        net_payments_minor=int(payment_row[1]),
    )


async def build_branch_debts(session: AsyncSession, actor: User, branch: Branch) -> DebtStats:
    """
    Формирует сводку долгов филиала на текущий момент.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch: ORM-модель филиала.

    Returns:
        DebtStats: Просроченные счета и неоплаченные посещения.

    Notes:
        Использует публичный отчёт `get_debts_report` модуля billing.

    Examples:
        >>> debts = await build_branch_debts(session, actor, branch)
    """
    reports = await get_debts_report(session, actor, branch_id=branch.id)

    if not reports:
        return DebtStats(
            currency=branch.currency,
            overdue_invoices_count=0,
            overdue_amount_minor=0,
            uncharged_attendances_count=0,
            debt_on_uncharged_attendance_enabled=False,
        )

    report = reports[0]

    return DebtStats(
        currency=report.currency,
        overdue_invoices_count=report.overdue_invoices_count,
        overdue_amount_minor=report.overdue_amount_minor,
        uncharged_attendances_count=report.uncharged_attendances_count,
        debt_on_uncharged_attendance_enabled=report.debt_on_uncharged_attendance_enabled,
    )


async def build_branch_leads(
    session: AsyncSession,
    branch_id: UUID,
    start_utc: datetime,
    end_utc: datetime,
) -> LeadConversionStats:
    """
    Считает конверсию лидов филиала за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        LeadConversionStats: Всего лидов, принятых и процент конверсии.

    Notes:
        Учитываются лиды, созданные в периоде; принятыми считаются лиды в
        статусе `accepted`.

    Examples:
        >>> leads = await build_branch_leads(session, branch_id, start_utc, end_utc)
    """
    accepted_expr: Any = func.coalesce(
        func.sum(case((Lead.status == LeadStatus.ACCEPTED.value, 1), else_=0)),
        0,
    )
    statement: Any = select(func.count(), accepted_expr).where(
        Lead.branch_id == branch_id,
        Lead.created_at >= start_utc,
        Lead.created_at < end_utc,
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()
    total: int = int(row[0])
    accepted: int = int(row[1])

    return LeadConversionStats(
        leads_total=total,
        leads_accepted=accepted,
        conversion_percent=calculate_percent(accepted, total),
    )


async def build_branch_teacher_ratings(
    session: AsyncSession,
    branch_id: UUID,
    start_utc: datetime,
    end_utc: datetime,
) -> tuple[float | None, int]:
    """
    Считает среднюю оценку преподавателей филиала за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.
        start_utc: Начало периода (UTC, включительно).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        tuple[float | None, int]: Средняя оценка (или `None`) и число оценок.

    Notes:
        Учитываются преподаватели, ведущие группы филиала или имеющие доступ к
        филиалу через `staff_branch_access`.

    Examples:
        >>> average, count = await build_branch_teacher_ratings(session, branch_id, start_utc, end_utc)
    """
    group_teachers: Any = (
        select(GroupTeacher.teacher_id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(Group.branch_id == branch_id)
    )
    access_teachers: Any = select(StaffBranchAccess.user_id).where(StaffBranchAccess.branch_id == branch_id)
    teacher_ids: Any = group_teachers.union(access_teachers)
    statement: Any = select(func.count(), func.avg(TeacherRating.rating)).where(
        TeacherRating.teacher_id.in_(teacher_ids),
        TeacherRating.created_at >= start_utc,
        TeacherRating.created_at < end_utc,
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return round_metric(row[1]), int(row[0])


async def compute_branch_analytics(
    session: AsyncSession,
    actor: User,
    branch: Branch,
    from_date: date,
    to_date: date,
    zone: ZoneInfo,
    start_utc: datetime,
    end_utc: datetime,
) -> BranchAnalyticsResponse:
    """
    Вычисляет отчёт филиала для уже проверенного периода.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch: ORM-модель филиала.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        zone: Часовой пояс периода.
        start_utc: Начало периода (UTC).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        BranchAnalyticsResponse: Полный отчёт филиала.

    Notes:
        Используется и отчётом филиала, и сводным обзором.

    Examples:
        >>> report = await compute_branch_analytics(session, actor, branch, ...)
    """
    groups_total, active_groups_total, capacity_total = await count_branch_groups(session, branch.id)
    active_students_total: int = await count_branch_active_students(session, branch.id)
    attendance: AttendanceStats = await aggregate_attendance_stats(
        session,
        LessonScope.BRANCH,
        branch.id,
        start_utc,
        end_utc,
    )
    revenue: RevenueStats = await build_branch_revenue(session, branch, start_utc, end_utc)
    debts: DebtStats = await build_branch_debts(session, actor, branch)
    leads: LeadConversionStats = await build_branch_leads(session, branch.id, start_utc, end_utc)
    rating_average, ratings_count = await build_branch_teacher_ratings(
        session,
        branch.id,
        start_utc,
        end_utc,
    )

    return BranchAnalyticsResponse(
        branch_id=branch.id,
        branch_name=branch.name,
        currency=branch.currency,
        period=build_period_info(from_date, to_date, zone),
        groups_total=groups_total,
        active_groups_total=active_groups_total,
        capacity_total=capacity_total,
        active_students_total=active_students_total,
        occupancy_percent=calculate_percent(active_students_total, capacity_total),
        attendance=attendance,
        revenue=revenue,
        debts=debts,
        leads=leads,
        teacher_rating_average=rating_average,
        teacher_ratings_count=ratings_count,
    )


async def get_branch_analytics(
    session: AsyncSession,
    actor: User,
    branch_id: UUID,
    from_date: date,
    to_date: date,
    timezone_name: str | None = None,
) -> BranchAnalyticsResponse:
    """
    Возвращает отчёт по филиалу за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: UUID филиала.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        timezone_name: Необязательный часовой пояс IANA (по умолчанию филиала).

    Returns:
        BranchAnalyticsResponse: Отчёт по филиалу.

    Raises:
        NotFoundError: Если филиал не найден или вне видимой области.
        ForbiddenError: Если роль не может просматривать отчёт филиала.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Выручка, долги и конверсия лидов доступны только администратору и
        директору; чужие филиалы неразличимы с несуществующими.

    Examples:
        >>> report = await get_branch_analytics(session, actor, branch_id, date(2027, 1, 1), date(2027, 1, 31))
    """
    branch: Branch = await get_analytics_branch(session, actor, branch_id)
    zone: ZoneInfo = resolve_analytics_timezone(timezone_name, branch.timezone)
    validate_analytics_dates(from_date, to_date, zone)
    start_utc, end_utc = period_bounds_utc(from_date, to_date, zone)

    return await compute_branch_analytics(session, actor, branch, from_date, to_date, zone, start_utc, end_utc)


def combine_attendance_stats(items: list[AttendanceStats]) -> AttendanceStats:
    """
    Суммирует статистику посещаемости нескольких отчётов.

    Args:
        items: Список статистик посещаемости.

    Returns:
        AttendanceStats: Объединённая статистика с пересчитанным процентом.

    Notes:
        Используется сводным обзором по филиалам.

    Examples:
        >>> total = combine_attendance_stats([first, second])
    """
    present: int = sum(item.present for item in items)
    late: int = sum(item.late for item in items)
    absent: int = sum(item.absent for item in items)
    excused: int = sum(item.excused for item in items)
    makeup_attended: int = sum(item.makeup_attended for item in items)
    total: int = sum(item.total_marks for item in items)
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


def group_revenue_by_currency(items: list[RevenueStats]) -> list[RevenueStats]:
    """
    Группирует выручку филиалов по валютам.

    Args:
        items: Выручка по филиалам.

    Returns:
        list[RevenueStats]: Агрегаты по валютам, упорядоченные по коду валюты.

    Notes:
        Используется сводным обзором.

    Examples:
        >>> grouped = group_revenue_by_currency(branch_reports_revenue)
    """
    totals: dict[str, dict[str, int]] = {}

    for item in items:
        bucket: dict[str, int] = totals.setdefault(
            item.currency,
            {
                "invoiced_minor": 0,
                "invoices_count": 0,
                "payments_minor": 0,
                "payments_count": 0,
                "refunds_minor": 0,
                "net_payments_minor": 0,
            },
        )
        bucket["invoiced_minor"] += item.invoiced_minor
        bucket["invoices_count"] += item.invoices_count
        bucket["payments_minor"] += item.payments_minor
        bucket["payments_count"] += item.payments_count
        bucket["refunds_minor"] += item.refunds_minor
        bucket["net_payments_minor"] += item.net_payments_minor

    return [RevenueStats(currency=currency, **totals[currency]) for currency in sorted(totals)]


def group_debts_by_currency(items: list[DebtStats]) -> list[DebtStats]:
    """
    Группирует сводки долгов филиалов по валютам.

    Args:
        items: Сводки долгов филиалов.

    Returns:
        list[DebtStats]: Агрегаты долгов по валютам, упорядоченные по коду.

    Notes:
        Флаг правила «посещение без оплаты создаёт долг» включается, если он
        включён хотя бы в одном филиале валюты.

    Examples:
        >>> debts = group_debts_by_currency(branch_debts)
    """
    totals: dict[str, dict[str, Any]] = {}

    for item in items:
        bucket: dict[str, Any] = totals.setdefault(
            item.currency,
            {
                "overdue_invoices_count": 0,
                "overdue_amount_minor": 0,
                "uncharged_attendances_count": 0,
                "enabled": False,
            },
        )
        bucket["overdue_invoices_count"] += item.overdue_invoices_count
        bucket["overdue_amount_minor"] += item.overdue_amount_minor
        bucket["uncharged_attendances_count"] += item.uncharged_attendances_count
        bucket["enabled"] = bool(bucket["enabled"] or item.debt_on_uncharged_attendance_enabled)

    return [
        DebtStats(
            currency=currency,
            overdue_invoices_count=int(totals[currency]["overdue_invoices_count"]),
            overdue_amount_minor=int(totals[currency]["overdue_amount_minor"]),
            uncharged_attendances_count=int(totals[currency]["uncharged_attendances_count"]),
            debt_on_uncharged_attendance_enabled=bool(totals[currency]["enabled"]),
        )
        for currency in sorted(totals)
    ]


def calculate_overview_rating(reports: list[BranchAnalyticsResponse]) -> tuple[float | None, int]:
    """
    Вычисляет взвешенную среднюю оценку преподавателей по отчётам филиалов.

    Args:
        reports: Отчёты филиалов.

    Returns:
        tuple[float | None, int]: Средняя оценка и общее число оценок.

    Notes:
        Использует средние и количество оценок каждого филиала.

    Examples:
        >>> average, count = calculate_overview_rating(reports)
    """
    weighted_sum: Decimal = Decimal("0")
    total_count: int = 0

    for report in reports:
        if report.teacher_rating_average is None or report.teacher_ratings_count == 0:
            continue

        weighted_sum += Decimal(str(report.teacher_rating_average)) * Decimal(report.teacher_ratings_count)
        total_count += report.teacher_ratings_count

    if total_count == 0:
        return None, 0

    return round_metric(weighted_sum / Decimal(total_count)), total_count


def sum_report_metric(reports: list[BranchAnalyticsResponse], field_name: str) -> int:
    """
    Суммирует целочисленное поле по отчётам филиалов.

    Args:
        reports: Отчёты филиалов.
        field_name: Имя суммируемого поля.

    Returns:
        int: Сумма значений поля по всем отчётам.

    Notes:
        Используется при сборке сводного обзора для уменьшения дублирования.

    Examples:
        >>> total = sum_report_metric(reports, "groups_total")
    """
    total: int = 0

    for report in reports:
        total += int(getattr(report, field_name))

    return total


def sum_leads_metric(reports: list[BranchAnalyticsResponse], field_name: str) -> int:
    """
    Суммирует целочисленное поле конверсии лидов по отчётам филиалов.

    Args:
        reports: Отчёты филиалов.
        field_name: Имя поля в `LeadConversionStats` (`leads_total` или `leads_accepted`).

    Returns:
        int: Сумма значений по всем отчётам.

    Notes:
        Используется при сборке сводного обзора для вложенной статистики лидов.

    Examples:
        >>> total = sum_leads_metric(reports, "leads_total")
    """
    total: int = 0

    for report in reports:
        total += int(getattr(report.leads, field_name))

    return total


def collect_report_attendance(reports: list[BranchAnalyticsResponse]) -> list[AttendanceStats]:
    """
    Извлекает статистику посещаемости из отчётов филиалов.

    Args:
        reports: Отчёты филиалов.

    Returns:
        list[AttendanceStats]: Статистики посещаемости в порядке отчётов.

    Notes:
        Результат передаётся в `combine_attendance_stats`.

    Examples:
        >>> items = collect_report_attendance(reports)
    """
    items: list[AttendanceStats] = []

    for report in reports:
        items.append(report.attendance)

    return items


def collect_report_revenue(reports: list[BranchAnalyticsResponse]) -> list[RevenueStats]:
    """
    Извлекает выручку из отчётов филиалов.

    Args:
        reports: Отчёты филиалов.

    Returns:
        list[RevenueStats]: Выручка в порядке отчётов.

    Notes:
        Результат передаётся в `group_revenue_by_currency`.

    Examples:
        >>> items = collect_report_revenue(reports)
    """
    items: list[RevenueStats] = []

    for report in reports:
        items.append(report.revenue)

    return items


def collect_report_debts(reports: list[BranchAnalyticsResponse]) -> list[DebtStats]:
    """
    Извлекает сводки долгов из отчётов филиалов.

    Args:
        reports: Отчёты филиалов.

    Returns:
        list[DebtStats]: Сводки долгов в порядке отчётов.

    Notes:
        Результат передаётся в `group_debts_by_currency`.

    Examples:
        >>> items = collect_report_debts(reports)
    """
    items: list[DebtStats] = []

    for report in reports:
        items.append(report.debts)

    return items


async def collect_overview_reports(
    session: AsyncSession,
    actor: User,
    branches: list[Branch],
    from_date: date,
    to_date: date,
    zone: ZoneInfo,
    start_utc: datetime,
    end_utc: datetime,
) -> list[BranchAnalyticsResponse]:
    """
    Вычисляет отчёты по всем видимым филиалам для сводного обзора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branches: Видимые филиалы.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        zone: Часовой пояс периода.
        start_utc: Начало периода (UTC).
        end_utc: Конец периода (UTC, не включительно).

    Returns:
        list[BranchAnalyticsResponse]: Отчёты филиалов в порядке списка филиалов.

    Notes:
        Использует `compute_branch_analytics` для каждого филиала.

    Examples:
        >>> reports = await collect_overview_reports(session, actor, branches, ...)
    """
    reports: list[BranchAnalyticsResponse] = []

    for branch in branches:
        report: BranchAnalyticsResponse = await compute_branch_analytics(
            session,
            actor,
            branch,
            from_date,
            to_date,
            zone,
            start_utc,
            end_utc,
        )
        reports.append(report)

    return reports


def build_overview_response(
    reports: list[BranchAnalyticsResponse],
    from_date: date,
    to_date: date,
    zone: ZoneInfo,
) -> OverviewAnalyticsResponse:
    """
    Собирает сводный обзор из отчётов филиалов.

    Args:
        reports: Отчёты филиалов.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        zone: Часовой пояс периода.

    Returns:
        OverviewAnalyticsResponse: Сводные агрегаты по видимым филиалам.

    Notes:
        Выручка, долги и посещаемость объединяются по валютам/отчётам; рейтинг
        преподавателей взвешивается по количеству оценок.

    Examples:
        >>> overview = build_overview_response(reports, from_date, to_date, zone)
    """
    capacity_total: int = sum_report_metric(reports, "capacity_total")
    active_students_total: int = sum_report_metric(reports, "active_students_total")
    leads_total: int = sum_leads_metric(reports, "leads_total")
    leads_accepted: int = sum_leads_metric(reports, "leads_accepted")
    rating_average, ratings_count = calculate_overview_rating(reports)
    attendance_items: list[AttendanceStats] = collect_report_attendance(reports)
    revenue_items: list[RevenueStats] = collect_report_revenue(reports)
    debts_items: list[DebtStats] = collect_report_debts(reports)
    leads: LeadConversionStats = LeadConversionStats(
        leads_total=leads_total,
        leads_accepted=leads_accepted,
        conversion_percent=calculate_percent(leads_accepted, leads_total),
    )

    return OverviewAnalyticsResponse(
        period=build_period_info(from_date, to_date, zone),
        branches_total=len(reports),
        groups_total=sum_report_metric(reports, "groups_total"),
        active_groups_total=sum_report_metric(reports, "active_groups_total"),
        capacity_total=capacity_total,
        active_students_total=active_students_total,
        occupancy_percent=calculate_percent(active_students_total, capacity_total),
        attendance=combine_attendance_stats(attendance_items),
        revenue_by_currency=group_revenue_by_currency(revenue_items),
        debts_by_currency=group_debts_by_currency(debts_items),
        leads=leads,
        teacher_rating_average=rating_average,
        teacher_ratings_count=ratings_count,
    )


async def get_overview_analytics(
    session: AsyncSession,
    actor: User,
    from_date: date,
    to_date: date,
    timezone_name: str | None = None,
) -> OverviewAnalyticsResponse:
    """
    Возвращает сводный обзор по всем видимым филиалам за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        from_date: Начальная дата периода.
        to_date: Конечная дата периода.
        timezone_name: Необязательный часовой пояс IANA (по умолчанию пояс
            первого видимого филиала или `UTC`).

    Returns:
        OverviewAnalyticsResponse: Сводные агрегаты по филиалам.

    Raises:
        ForbiddenError: Если роль не может просматривать обзор.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Выручка и долги группируются по валютам, так как филиалы могут работать
        в разных валютах. Пустой список филиалов возвращает нулевые показатели.

    Examples:
        >>> overview = await get_overview_analytics(session, actor, date(2027, 1, 1), date(2027, 1, 31))
    """
    branches: list[Branch] = await list_visible_branches(session, actor)
    default_tz: str = branches[0].timezone if branches else DEFAULT_TIMEZONE
    zone: ZoneInfo = resolve_analytics_timezone(timezone_name, default_tz)
    validate_analytics_dates(from_date, to_date, zone)
    start_utc, end_utc = period_bounds_utc(from_date, to_date, zone)
    reports: list[BranchAnalyticsResponse] = await collect_overview_reports(
        session,
        actor,
        branches,
        from_date,
        to_date,
        zone,
        start_utc,
        end_utc,
    )

    return build_overview_response(reports, from_date, to_date, zone)


__all__ = [
    "ACTIVE_GROUP_STATUSES",
    "build_branch_debts",
    "build_branch_leads",
    "build_branch_revenue",
    "build_branch_teacher_ratings",
    "build_overview_response",
    "build_period_info",
    "calculate_overview_rating",
    "collect_overview_reports",
    "collect_report_attendance",
    "collect_report_debts",
    "collect_report_revenue",
    "combine_attendance_stats",
    "compute_branch_analytics",
    "count_branch_active_students",
    "count_branch_groups",
    "get_branch_analytics",
    "get_overview_analytics",
    "group_debts_by_currency",
    "group_revenue_by_currency",
    "sum_leads_metric",
    "sum_report_metric",
]
