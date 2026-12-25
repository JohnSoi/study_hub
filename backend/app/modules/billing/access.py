"""
Проверки доступа и загрузка сущностей модуля billing.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ForbiddenError, NotFoundError, UnprocessableError, UserRole
from app.modules.catalog import SubscriptionPlan
from app.modules.groups import Group, GroupStudent, GuardianLink, GuardianLinkStatus
from app.modules.identity import User, get_user_by_id
from app.modules.organization import VisibleBranches, resolve_visible_branches

from .models import Invoice, Payment, Subscription


async def get_student_user_or_404(session: AsyncSession, student_id: UUID) -> User:
    """
    Возвращает пользователя-студента по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        User: Найденный пользователь с ролью `student`.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не студент или неактивен.

    Notes:
        Используется при выставлении счёта и доступе к финансам студента.

    Examples:
        >>> student = await get_student_user_or_404(session, student_id)
    """
    user: User | None = await get_user_by_id(session, student_id)

    if user is None:
        raise NotFoundError()

    if user.role != UserRole.STUDENT.value:
        raise UnprocessableError("Пользователь не является студентом.", code="user_not_student")

    if not user.is_active:
        raise UnprocessableError("Студент неактивен.", code="user_inactive")

    return user


async def get_plan_or_404(session: AsyncSession, plan_id: UUID) -> SubscriptionPlan:
    """
    Возвращает тариф курса по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        plan_id: UUID тарифа.

    Returns:
        SubscriptionPlan: Найденный тариф.

    Raises:
        NotFoundError: Если тариф не существует.

    Notes:
        Сумма и валюта счёта берутся из тарифа.

    Examples:
        >>> plan = await get_plan_or_404(session, plan_id)
    """
    statement: Any = select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
    result: Any = await session.execute(statement)
    plan: SubscriptionPlan | None = result.scalar_one_or_none()

    if plan is None:
        raise NotFoundError()

    return plan


async def get_invoice_or_404(session: AsyncSession, invoice_id: UUID) -> Invoice:
    """
    Возвращает счёт по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice_id: UUID счёта.

    Returns:
        Invoice: Найденный счёт.

    Raises:
        NotFoundError: Если счёт не существует.

    Notes:
        Используется оплатой, отменой и возвратом.

    Examples:
        >>> invoice = await get_invoice_or_404(session, invoice_id)
    """
    statement: Any = select(Invoice).where(Invoice.id == invoice_id)
    result: Any = await session.execute(statement)
    invoice: Invoice | None = result.scalar_one_or_none()

    if invoice is None:
        raise NotFoundError()

    return invoice


async def get_subscription_or_404(session: AsyncSession, subscription_id: UUID) -> Subscription:
    """
    Возвращает абонемент по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        subscription_id: UUID абонемента.

    Returns:
        Subscription: Найденный абонемент.

    Raises:
        NotFoundError: Если абонемент не существует.

    Notes:
        Используется ручной корректировкой абонемента.

    Examples:
        >>> subscription = await get_subscription_or_404(session, subscription_id)
    """
    statement: Any = select(Subscription).where(Subscription.id == subscription_id)
    result: Any = await session.execute(statement)
    subscription: Subscription | None = result.scalar_one_or_none()

    if subscription is None:
        raise NotFoundError()

    return subscription


async def get_payment_by_key(session: AsyncSession, idempotency_key: str) -> Payment | None:
    """
    Находит платёж по ключу идемпотентности.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        idempotency_key: Составной ключ идемпотентности для БД.

    Returns:
        Payment | None: Найденный платёж или `None`.

    Notes:
        Повтор запроса с тем же ключом возвращает существующий платёж.

    Examples:
        >>> payment = await get_payment_by_key(session, key)
    """
    statement: Any = select(Payment).where(Payment.idempotency_key == idempotency_key)
    result: Any = await session.execute(statement)
    payment: Payment | None = result.scalar_one_or_none()

    return payment


async def student_has_visible_branch_relation(
    session: AsyncSession,
    student_id: UUID,
    visible_branches: frozenset[UUID],
) -> bool:
    """
    Проверяет связь студента с видимыми филиалами сотрудника.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        visible_branches: Множество видимых UUID филиалов.

    Returns:
        bool: `True`, если есть счета или активные группы студента в этих филиалах.

    Notes:
        Используется для разграничения доступа директора к финансам студента.

    Examples:
        >>> visible = await student_has_visible_branch_relation(session, student_id, branches)
    """

    if not visible_branches:
        return False

    invoice_stmt: Any = (
        select(Invoice.id).where(Invoice.student_id == student_id, Invoice.branch_id.in_(visible_branches)).limit(1)
    )
    invoice_result: Any = await session.execute(invoice_stmt)

    if invoice_result.scalar_one_or_none() is not None:
        return True

    group_stmt: Any = (
        select(Group.id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(GroupStudent.student_id == student_id, Group.branch_id.in_(visible_branches))
        .limit(1)
    )
    group_result: Any = await session.execute(group_stmt)

    return group_result.scalar_one_or_none() is not None


async def is_active_guardian_for_student(session: AsyncSession, guardian_id: UUID, student_id: UUID) -> bool:
    """
    Проверяет активную связь родителя со студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        guardian_id: UUID родителя.
        student_id: UUID студента.

    Returns:
        bool: `True`, если связь существует в статусе `active`.

    Notes:
        Родитель видит счета, абонементы и журнал подопечного.

    Examples:
        >>> allowed = await is_active_guardian_for_student(session, guardian_id, student_id)
    """
    statement: Any = (
        select(GuardianLink.id)
        .where(
            GuardianLink.guardian_id == guardian_id,
            GuardianLink.student_id == student_id,
            GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def manager_has_student_lead(session: AsyncSession, manager_id: UUID, student_id: UUID) -> bool:
    """
    Проверяет, что студент пришёл по лиду менеджера.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        manager_id: UUID менеджера.
        student_id: UUID студента.

    Returns:
        bool: `True`, если есть лид с `assigned_manager_id` и `student_id`.

    Notes:
        Менеджер видит финансы только студентов своих принятых лидов.

    Examples:
        >>> allowed = await manager_has_student_lead(session, manager_id, student_id)
    """

    from app.modules.crm import Lead

    statement: Any = (
        select(Lead.id).where(Lead.assigned_manager_id == manager_id, Lead.student_id == student_id).limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def ensure_parent_finance_access(
    session: AsyncSession,
    actor: User,
    student: User,
) -> User:
    """
    Проверяет доступ родителя к финансам подопечного.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Родитель или куратор.
        student: Целевой студент.

    Returns:
        User: Целевой студент при наличии активной связи.

    Raises:
        NotFoundError: Если активной связи со студентом нет.

    Notes:
        Неподтверждённая или отозванная связь доступа не даёт.

    Examples:
        >>> student = await ensure_parent_finance_access(session, actor, student)
    """

    if not await is_active_guardian_for_student(session, actor.id, student.id):
        raise NotFoundError()

    return student


async def ensure_manager_finance_access(
    session: AsyncSession,
    actor: User,
    student: User,
) -> User:
    """
    Проверяет доступ менеджера к финансам студента из его лида.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Менеджер.
        student: Целевой студент.

    Returns:
        User: Целевой студент, привязанный к лиду менеджера.

    Raises:
        NotFoundError: Если у менеджера нет лида с этим студентом.

    Notes:
        Менеджер видит только студентов своих принятых лидов.

    Examples:
        >>> student = await ensure_manager_finance_access(session, actor, student)
    """

    if not await manager_has_student_lead(session, actor.id, student.id):
        raise NotFoundError()

    return student


async def ensure_staff_branch_finance_access(
    session: AsyncSession,
    actor: User,
    student: User,
) -> User:
    """
    Проверяет доступ администратора/директора к финансам студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        student: Целевой студент.

    Returns:
        User: Целевой студент при наличии связи с видимым филиалом.

    Raises:
        NotFoundError: Если студент не связан с видимыми филиалами.

    Notes:
        Связь определяется по счетам или группам студента в видимых филиалах.

    Examples:
        >>> student = await ensure_staff_branch_finance_access(session, actor, student)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not await student_has_visible_branch_relation(session, student.id, scope.visible):
        raise NotFoundError()

    return student


async def ensure_student_finance_access(
    session: AsyncSession,
    actor: User,
    student_id: UUID,
) -> User:
    """
    Проверяет право пользователя читать финансы студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: UUID студента.

    Returns:
        User: Целевой пользователь-студент.

    Raises:
        NotFoundError: Если студент не найден или недоступен пользователю.
        UnprocessableError: Если цель не студент или неактивна.

    Notes:
        Студент видит только себя; родитель — подопечных с активной связью;
        менеджер — студентов своих лидов; админ/директор — студентов видимых
        филиалов (админ с `has_all_branches` — всех).

    Examples:
        >>> student = await ensure_student_finance_access(session, actor, student_id)
    """
    student: User = await get_student_user_or_404(session, student_id)

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return student

    if actor.role == UserRole.STUDENT.value:
        if actor.id != student.id:
            raise NotFoundError()

        return student

    if actor.role == UserRole.PARENT.value:
        return await ensure_parent_finance_access(session, actor, student)

    if actor.role == UserRole.MANAGER.value:
        return await ensure_manager_finance_access(session, actor, student)

    if actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        return await ensure_staff_branch_finance_access(session, actor, student)

    raise ForbiddenError()


async def ensure_finance_branch_access(session: AsyncSession, actor: User, branch_id: UUID) -> None:
    """
    Проверяет, что филиал доступен сотруднику финансов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: UUID филиала.

    Returns:
        None: Функция ничего не возвращает.

    Raises:
        NotFoundError: Если филиал не входит в видимую область.

    Notes:
        Используется фильтром счетов и отчётом по долгам.

    Examples:
        >>> await ensure_finance_branch_access(session, actor, branch_id)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if branch_id not in scope.visible:
        raise NotFoundError()


__all__ = [
    "ensure_finance_branch_access",
    "ensure_manager_finance_access",
    "ensure_parent_finance_access",
    "ensure_staff_branch_finance_access",
    "ensure_student_finance_access",
    "get_invoice_or_404",
    "get_payment_by_key",
    "get_plan_or_404",
    "get_student_user_or_404",
    "get_subscription_or_404",
    "is_active_guardian_for_student",
    "manager_has_student_lead",
    "student_has_visible_branch_relation",
]
