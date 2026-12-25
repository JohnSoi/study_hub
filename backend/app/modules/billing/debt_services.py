"""
Сервисы отчёта по долгам модуля billing.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.groups import Group
from app.modules.identity import User
from app.modules.organization import (
    Branch,
    BranchFeature,
    get_visible_branch,
    list_visible_branches,
)
from app.modules.schedule import Lesson

from .consts import (
    DEBT_ON_UNCHARGED_ATTENDANCE_FEATURE_KEY,
    INVOICE_UNPAID_STATUS,
    UNCHARGED_DEBT_ATTENDANCE_STATUSES,
)
from .models import Invoice
from .schemas import BranchDebtResponse


async def branch_has_debt_feature(session: AsyncSession, branch_id: UUID) -> bool:
    """
    Проверяет включённость правила «посещение без оплаты создаёт долг».

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        bool: `True`, если feature-флаг филиала включён.

    Notes:
        Отсутствие записи флага означает выключенное правило.

    Examples:
        >>> enabled = await branch_has_debt_feature(session, branch_id)
    """
    statement: Any = select(BranchFeature.enabled).where(
        BranchFeature.branch_id == branch_id,
        BranchFeature.feature_key == DEBT_ON_UNCHARGED_ATTENDANCE_FEATURE_KEY,
    )
    result: Any = await session.execute(statement)
    enabled: bool | None = result.scalar_one_or_none()

    return bool(enabled)


async def sum_overdue_invoices(session: AsyncSession, branch_id: UUID, now: datetime) -> tuple[int, int]:
    """
    Считает просроченные неоплаченные счета филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.
        now: Текущее время UTC.

    Returns:
        tuple[int, int]: Количество счетов и их сумма в минорных единицах.

    Notes:
        Долг по счёту возникает при статусе `unpaid` и `due_at < now`.

    Examples:
        >>> count, amount = await sum_overdue_invoices(session, branch_id, now)
    """
    statement: Any = select(func.count(), func.coalesce(func.sum(Invoice.amount_minor), 0)).where(
        Invoice.branch_id == branch_id,
        Invoice.status == INVOICE_UNPAID_STATUS,
        Invoice.due_at < now,
    )
    result: Any = await session.execute(statement)
    row: Any = result.one()

    return int(row[0]), int(row[1])


async def count_uncharged_attendances(session: AsyncSession, branch_id: UUID) -> int:
    """
    Считает посещения без списания с абонемента в филиале.

    Args:
        session: AsyncSession: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        int: Количество отметок с `charged = false` и списываемым статусом.

    Notes:
        Локальный импорт модели `Attendance` избегает циклической зависимости
        `attendance -> billing -> attendance`.

    Examples:
        >>> count = await count_uncharged_attendances(session, branch_id)
    """

    from app.modules.attendance import Attendance

    statement: Any = (
        select(func.count())
        .select_from(Attendance)
        .join(Lesson, Lesson.id == Attendance.lesson_id)
        .join(Group, Group.id == Lesson.group_id)
        .where(
            Group.branch_id == branch_id,
            Attendance.charged.is_(False),
            Attendance.status.in_(UNCHARGED_DEBT_ATTENDANCE_STATUSES),
        )
    )
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def build_branch_debt(session: AsyncSession, branch: Branch, now: datetime) -> BranchDebtResponse:
    """
    Собирает сводку долгов по одному филиалу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: ORM-модель филиала.
        now: Текущее время UTC.

    Returns:
        BranchDebtResponse: Сводка по долгам филиала.

    Notes:
        Посещения без списания учитываются только при включённом feature-флаге
        `debt_on_uncharged_attendance`.

    Examples:
        >>> debt = await build_branch_debt(session, branch, now)
    """
    overdue_count, overdue_amount = await sum_overdue_invoices(session, branch.id, now)
    feature_enabled: bool = await branch_has_debt_feature(session, branch.id)
    uncharged_count: int = 0

    if feature_enabled:
        uncharged_count = await count_uncharged_attendances(session, branch.id)

    return BranchDebtResponse(
        branch_id=branch.id,
        branch_name=branch.name,
        overdue_invoices_count=overdue_count,
        overdue_amount_minor=overdue_amount,
        uncharged_attendances_count=uncharged_count,
        debt_on_uncharged_attendance_enabled=feature_enabled,
        currency=branch.currency,
    )


async def get_debts_report(
    session: AsyncSession,
    actor: User,
    branch_id: UUID | None = None,
) -> list[BranchDebtResponse]:
    """
    Возвращает отчёт по долгам видимых филиалов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: Необязательный UUID филиала для фильтра.

    Returns:
        list[BranchDebtResponse]: Сводки по филиалам в алфавитном порядке.

    Raises:
        NotFoundError: Если указанный филиал не виден пользователю.

    Notes:
        Без `branch_id` возвращаются все видимые филиалы; администратор
        с `has_all_branches` видит все филиалы.

    Examples:
        >>> report = await get_debts_report(session, actor)
    """
    now: datetime = datetime.now(UTC)
    branches: list[Branch]

    if branch_id is not None:
        branches = [await get_visible_branch(session, actor, branch_id)]
    else:
        branches = await list_visible_branches(session, actor)

    report: list[BranchDebtResponse] = []

    for branch in branches:
        report.append(await build_branch_debt(session, branch, now))

    return report


__all__ = [
    "branch_has_debt_feature",
    "build_branch_debt",
    "count_uncharged_attendances",
    "get_debts_report",
    "sum_overdue_invoices",
]
