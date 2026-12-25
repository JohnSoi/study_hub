"""
Проверки доступа и загрузка сущностей модуля compensation.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import NotFoundError, UserRole
from app.modules.groups import Group, GroupTeacher
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    Branch,
    StaffBranchAccess,
    VisibleBranches,
    get_manageable_branch,
    get_visible_branch,
    resolve_visible_branches,
)

from .models import ManagerRule, PayrollAccrual, PayrollPeriod, TeacherRate


async def get_teacher_or_404(session: AsyncSession, teacher_id: UUID) -> User:
    """
    Возвращает активного преподавателя по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        User: Найденный преподаватель.

    Raises:
        NotFoundError: Если пользователь не найден или не является преподавателем.

    Notes:
        Используется операциями со ставками преподавателя.

    Examples:
        >>> teacher = await get_teacher_or_404(session, teacher_id)
    """
    user: User | None = await get_user_by_id(session, teacher_id)

    if user is None or user.role != UserRole.TEACHER.value:
        raise NotFoundError()

    return user


async def director_has_teacher_in_visible_branches(
    session: AsyncSession,
    teacher_id: UUID,
    visible_branches: frozenset[UUID],
) -> bool:
    """
    Проверяет связь преподавателя с видимыми филиалами директора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        visible_branches: Множество видимых UUID филиалов.

    Returns:
        bool: `True`, если преподаватель имеет доступ к филиалу или ведёт группу
        в видимом филиале.

    Notes:
        Используется доступом директора к ставкам преподавателя.

    Examples:
        >>> visible = await director_has_teacher_in_visible_branches(session, teacher_id, branches)
    """

    if not visible_branches:
        return False

    access_stmt: Any = (
        select(StaffBranchAccess.id)
        .where(StaffBranchAccess.user_id == teacher_id, StaffBranchAccess.branch_id.in_(visible_branches))
        .limit(1)
    )
    access_result: Any = await session.execute(access_stmt)

    if access_result.scalar_one_or_none() is not None:
        return True

    group_stmt: Any = (
        select(GroupTeacher.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(GroupTeacher.teacher_id == teacher_id, Group.branch_id.in_(visible_branches))
        .limit(1)
    )
    group_result: Any = await session.execute(group_stmt)

    return group_result.scalar_one_or_none() is not None


async def ensure_teacher_rates_access(session: AsyncSession, actor: User, teacher_id: UUID) -> User:
    """
    Проверяет право просматривать ставки преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        teacher_id: UUID преподавателя.

    Returns:
        User: Найденный преподаватель.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.

    Notes:
        Преподаватель видит только свои ставки; директор — преподавателей
        видимых филиалов; администратор — всех.

    Examples:
        >>> teacher = await ensure_teacher_rates_access(session, actor, teacher_id)
    """
    teacher: User = await get_teacher_or_404(session, teacher_id)

    if actor.role == UserRole.ADMIN.value:
        return teacher

    if actor.role == UserRole.TEACHER.value:
        if actor.id != teacher.id:
            raise NotFoundError()

        return teacher

    if actor.role == UserRole.DIRECTOR.value:
        scope: VisibleBranches = await resolve_visible_branches(session, actor)

        if not await director_has_teacher_in_visible_branches(session, teacher.id, scope.visible):
            raise NotFoundError()

        return teacher

    raise NotFoundError()


async def get_manager_rule_branch(session: AsyncSession, actor: User, branch_id: UUID) -> Branch:
    """
    Проверяет доступ к филиалу правила менеджера.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор.
        branch_id: UUID филиала.

    Returns:
        Branch: Филиал с правом управления.

    Raises:
        NotFoundError: Если филиал не найден или не виден.
        ForbiddenError: Если нет `manage`-доступа к филиалу.

    Notes:
        Делегирует проверку `get_manageable_branch`.

    Examples:
        >>> branch = await get_manager_rule_branch(session, actor, branch_id)
    """

    return await get_manageable_branch(session, actor, branch_id)


async def get_payroll_period_or_404(session: AsyncSession, period_id: UUID) -> PayrollPeriod:
    """
    Возвращает выплатной период по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        period_id: UUID периода.

    Returns:
        PayrollPeriod: Найденный период.

    Raises:
        NotFoundError: Если период не существует.

    Notes:
        Используется закрытием периода и выгрузкой ведомости.

    Examples:
        >>> period = await get_payroll_period_or_404(session, period_id)
    """
    statement: Any = select(PayrollPeriod).where(PayrollPeriod.id == period_id)
    result: Any = await session.execute(statement)
    period: PayrollPeriod | None = result.scalar_one_or_none()

    if period is None:
        raise NotFoundError()

    return period


async def get_manageable_payroll_period(session: AsyncSession, actor: User, period_id: UUID) -> PayrollPeriod:
    """
    Возвращает выплатной период с проверкой права управления филиалом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала.
        period_id: UUID периода.

    Returns:
        PayrollPeriod: Период с доступом управления.

    Raises:
        NotFoundError: Если период или филиал не найдены/не видимы.
        ForbiddenError: Если нет `manage`-доступа к филиалу периода.

    Notes:
        Закрытие периода и выгрузка доступны только с доступом управления.

    Examples:
        >>> period = await get_manageable_payroll_period(session, actor, period_id)
    """
    period: PayrollPeriod = await get_payroll_period_or_404(session, period_id)
    await get_manageable_branch(session, actor, period.branch_id)

    return period


async def get_visible_payroll_branch(session: AsyncSession, actor: User, branch_id: UUID) -> Branch:
    """
    Возвращает филиал, видимый пользователю для чтения ведомости.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: UUID филиала.

    Returns:
        Branch: Видимый филиал.

    Raises:
        NotFoundError: Если филиал не найден или не виден.

    Notes:
        Используется фильтрацией списков начислений и периодов.

    Examples:
        >>> branch = await get_visible_payroll_branch(session, actor, branch_id)
    """

    return await get_visible_branch(session, actor, branch_id)


async def list_accruals_for_actor(
    session: AsyncSession,
    actor: User,
    *,
    branch_id: UUID | None,
    recipient_id: UUID | None,
    payroll_period_id: UUID | None,
    status: str | None,
) -> list[PayrollAccrual]:
    """
    Возвращает начисления согласно области видимости роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        branch_id: Необязательный фильтр по филиалу.
        recipient_id: Необязательный фильтр по получателю.
        payroll_period_id: Необязательный фильтр по периоду.
        status: Необязательный фильтр по статусу начисления.

    Returns:
        list[PayrollAccrual]: Начисления от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Админ/директор видят видимые филиалы; менеджер и преподаватель — только
        свои начисления (по `recipient_id`).

    Examples:
        >>> accruals = await list_accruals_for_actor(
        ...     session,
        ...     actor,
        ...     branch_id=None,
        ...     recipient_id=None,
        ...     payroll_period_id=None,
        ...     status=None,
        ... )
    """
    statement: Any = select(PayrollAccrual)

    if actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        if branch_id is not None:
            await get_visible_payroll_branch(session, actor, branch_id)
            statement = statement.where(PayrollAccrual.branch_id == branch_id)
        else:
            scope: VisibleBranches = await resolve_visible_branches(session, actor)
            statement = statement.where(PayrollAccrual.branch_id.in_(scope.visible))
    else:
        statement = statement.where(PayrollAccrual.recipient_id == actor.id)

        if branch_id is not None:
            statement = statement.where(PayrollAccrual.branch_id == branch_id)

    if recipient_id is not None:
        statement = statement.where(PayrollAccrual.recipient_id == recipient_id)

    if payroll_period_id is not None:
        statement = statement.where(PayrollAccrual.payroll_period_id == payroll_period_id)

    if status is not None:
        statement = statement.where(PayrollAccrual.status == status)

    statement = statement.order_by(PayrollAccrual.created_at.desc())
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_teacher_rates_raw(session: AsyncSession, teacher_id: UUID) -> list[TeacherRate]:
    """
    Возвращает ставки преподавателя из БД.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        list[TeacherRate]: Ставки от новых к старым.

    Notes:
        Включает базовые (`course_id = null`) и курсовые ставки.

    Examples:
        >>> rates = await list_teacher_rates_raw(session, teacher_id)
    """
    statement: Any = (
        select(TeacherRate).where(TeacherRate.teacher_id == teacher_id).order_by(TeacherRate.valid_from.desc())
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def find_active_manager_rule(
    session: AsyncSession,
    manager_id: UUID,
    branch_id: UUID,
    at_time: datetime,
) -> ManagerRule | None:
    """
    Находит действующее правило оплаты менеджера в филиале.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        manager_id: UUID менеджера.
        branch_id: UUID филиала.
        at_time: Момент проверки действия правила.

    Returns:
        ManagerRule | None: Действующее правило или `None`.

    Notes:
        При нескольких пересекающихся правилах выбирается самое позднее
        по `valid_from`.

    Examples:
        >>> rule = await find_active_manager_rule(session, manager_id, branch_id, now)
    """
    statement: Any = (
        select(ManagerRule)
        .where(
            ManagerRule.manager_id == manager_id,
            ManagerRule.branch_id == branch_id,
            ManagerRule.valid_from <= at_time,
            (ManagerRule.valid_to.is_(None)) | (ManagerRule.valid_to > at_time),
        )
        .order_by(ManagerRule.valid_from.desc())
        .limit(1)
    )
    result: Any = await session.execute(statement)
    rule: ManagerRule | None = result.scalar_one_or_none()

    return rule


__all__ = [
    "director_has_teacher_in_visible_branches",
    "ensure_teacher_rates_access",
    "find_active_manager_rule",
    "get_manager_rule_branch",
    "get_manageable_payroll_period",
    "get_payroll_period_or_404",
    "get_teacher_or_404",
    "get_visible_payroll_branch",
    "list_accruals_for_actor",
    "list_teacher_rates_raw",
]
