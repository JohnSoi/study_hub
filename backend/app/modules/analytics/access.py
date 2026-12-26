"""
Проверки доступа и загрузка контекста отчётов модуля analytics.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ForbiddenError, NotFoundError, UserRole
from app.modules.billing import Invoice
from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    GroupTeacher,
    GuardianLink,
    GuardianLinkStatus,
    get_group_or_404,
    get_visible_group,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    Branch,
    StaffBranchAccess,
    VisibleBranches,
    get_visible_branch,
    resolve_visible_branches,
)


async def get_analytics_branch(session: AsyncSession, actor: User, branch_id: UUID) -> Branch:
    """
    Возвращает филиал, видимый пользователю для отчёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: UUID филиала.

    Returns:
        Branch: Видимый филиал.

    Raises:
        NotFoundError: Если филиал не существует или не виден пользователю.
        ForbiddenError: Если роль не может просматривать отчёт филиала.

    Notes:
        Чужой филиал скрывается за `404`; проверка роли дублируется в API.

    Examples:
        >>> branch = await get_analytics_branch(session, actor, branch_id)
    """

    if actor.role not in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        raise ForbiddenError()

    return await get_visible_branch(session, actor, branch_id)


async def get_analytics_group(session: AsyncSession, actor: User, group_id: UUID) -> Group:
    """
    Возвращает группу, видимую пользователю для отчёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник с доступом к отчёту группы.
        group_id: UUID группы.

    Returns:
        Group: Видимая группа.

    Raises:
        NotFoundError: Если группа не существует или не входит в видимую область.
        ForbiddenError: Если роль не может просматривать отчёт группы.

    Notes:
        Использует правила видимости групп: администратор, директор, завуч своих
        групп и преподаватель своих назначений.

    Examples:
        >>> group = await get_analytics_group(session, actor, group_id)
    """

    if actor.role not in {
        UserRole.ADMIN.value,
        UserRole.DIRECTOR.value,
        UserRole.ACADEMIC_HEAD.value,
        UserRole.TEACHER.value,
    }:
        raise ForbiddenError()

    return await get_visible_group(session, actor, group_id)


async def teacher_belongs_to_academic_head(session: AsyncSession, academic_head_id: UUID, teacher_id: UUID) -> bool:
    """
    Проверяет, назначен ли преподаватель в группу завуча.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        academic_head_id: UUID завуча.
        teacher_id: UUID преподавателя.

    Returns:
        bool: `True`, если есть группа с этим завучем и назначением преподавателя.

    Notes:
        Используется в отчёте преподавателя для ограничения видимости завучем.

    Examples:
        >>> allowed = await teacher_belongs_to_academic_head(session, head_id, teacher_id)
    """
    statement: Any = (
        select(GroupTeacher.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(GroupTeacher.teacher_id == teacher_id, Group.academic_head_id == academic_head_id)
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def teacher_linked_to_branch_scope(
    session: AsyncSession,
    teacher_id: UUID,
    visible_branches: frozenset[UUID],
) -> bool:
    """
    Проверяет связь преподавателя с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        visible_branches: Множество видимых UUID филиалов.

    Returns:
        bool: `True`, если преподаватель ведёт группу в видимом филиале или имеет
        доступ к нему через `staff_branch_access`.

    Notes:
        Используется директором для доступа к отчёту преподавателя.

    Examples:
        >>> allowed = await teacher_linked_to_branch_scope(session, teacher_id, visible)
    """

    if not visible_branches:
        return False

    group_stmt: Any = (
        select(GroupTeacher.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(GroupTeacher.teacher_id == teacher_id, Group.branch_id.in_(visible_branches))
        .limit(1)
    )
    group_result: Any = await session.execute(group_stmt)

    if group_result.scalar_one_or_none() is not None:
        return True

    access_stmt: Any = (
        select(StaffBranchAccess.id)
        .where(StaffBranchAccess.user_id == teacher_id, StaffBranchAccess.branch_id.in_(visible_branches))
        .limit(1)
    )
    access_result: Any = await session.execute(access_stmt)

    return access_result.scalar_one_or_none() is not None


def ensure_teacher_role_allowed(actor: User) -> None:
    """
    Проверяет допустимость роли для отчёта преподавателя.

    Args:
        actor: Аутентифицированный пользователь.

    Raises:
        ForbiddenError: Если роль не может просматривать отчёт преподавателя.

    Notes:
        Допускаются администратор, директор, завуч и преподаватель.

    Examples:
        >>> ensure_teacher_role_allowed(actor)
    """
    allowed_roles: frozenset[str] = frozenset(
        {
            UserRole.ADMIN.value,
            UserRole.DIRECTOR.value,
            UserRole.ACADEMIC_HEAD.value,
            UserRole.TEACHER.value,
        }
    )

    if actor.role not in allowed_roles:
        raise ForbiddenError()


async def get_analytics_teacher(session: AsyncSession, actor: User, teacher_id: UUID) -> User:
    """
    Возвращает преподавателя, доступного пользователю для отчёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник с доступом к отчёту преподавателя.
        teacher_id: UUID преподавателя.

    Returns:
        User: Найденный преподаватель.

    Raises:
        NotFoundError: Если преподаватель не найден или не видим пользователю.
        ForbiddenError: Если роль не может просматривать отчёт преподавателя.

    Notes:
        Администратор видит всех; преподаватель — только себя; завуч — только
        преподавателей своих групп; директор — преподавателей видимых филиалов.

    Examples:
        >>> teacher = await get_analytics_teacher(session, actor, teacher_id)
    """
    ensure_teacher_role_allowed(actor)
    teacher: User | None = await get_user_by_id(session, teacher_id)

    if teacher is None or teacher.role != UserRole.TEACHER.value:
        raise NotFoundError()

    if actor.role == UserRole.ADMIN.value:
        return teacher

    if actor.role == UserRole.TEACHER.value:
        if actor.id != teacher.id:
            raise NotFoundError()

        return teacher

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        if not await teacher_belongs_to_academic_head(session, actor.id, teacher.id):
            raise NotFoundError()

        return teacher

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not await teacher_linked_to_branch_scope(session, teacher.id, scope.visible):
        raise NotFoundError()

    return teacher


async def guardian_has_active_link(session: AsyncSession, guardian_id: UUID, student_id: UUID) -> bool:
    """
    Проверяет активную подтверждённую связь родителя со студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        guardian_id: UUID родителя.
        student_id: UUID студента.

    Returns:
        bool: `True`, если связь существует в статусе `active`.

    Notes:
        Используется для доступа родителя к отчёту подопечного.

    Examples:
        >>> allowed = await guardian_has_active_link(session, guardian_id, student_id)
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


async def student_linked_to_visible_branches(
    session: AsyncSession,
    student_id: UUID,
    visible_branches: frozenset[UUID],
) -> bool:
    """
    Проверяет связь студента с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        visible_branches: Множество видимых UUID филиалов.

    Returns:
        bool: `True`, если есть счёт или запись в группу филиала из области видимости.

    Notes:
        Используется администратором и директором для доступа к отчёту студента.

    Examples:
        >>> allowed = await student_linked_to_visible_branches(session, student_id, visible)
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
        select(GroupStudent.id)
        .join(Group, Group.id == GroupStudent.group_id)
        .where(GroupStudent.student_id == student_id, Group.branch_id.in_(visible_branches))
        .limit(1)
    )
    group_result: Any = await session.execute(group_stmt)

    return group_result.scalar_one_or_none() is not None


def ensure_student_role_allowed(actor: User) -> None:
    """
    Проверяет допустимость роли для отчёта студента.

    Args:
        actor: Аутентифицированный пользователь.

    Raises:
        ForbiddenError: Если роль не может просматривать отчёт студента.

    Notes:
        Допускаются администратор, директор, студент и родитель.

    Examples:
        >>> ensure_student_role_allowed(actor)
    """
    allowed_roles: frozenset[str] = frozenset(
        {
            UserRole.ADMIN.value,
            UserRole.DIRECTOR.value,
            UserRole.STUDENT.value,
            UserRole.PARENT.value,
        }
    )

    if actor.role not in allowed_roles:
        raise ForbiddenError()


async def get_analytics_student(session: AsyncSession, actor: User, student_id: UUID) -> User:
    """
    Возвращает студента, доступного пользователю для отчёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: UUID студента.

    Returns:
        User: Найденный пользователь с ролью `student`.

    Raises:
        NotFoundError: Если студент не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать отчёт студента.

    Notes:
        Студент видит только себя; родитель — подопечных с активной связью;
        администратор/директор — студентов, связанных с видимыми филиалами
        (администратор с `has_all_branches` — всех). Преподаватель, завуч и
        менеджер получают `403`.

    Examples:
        >>> student = await get_analytics_student(session, actor, student_id)
    """
    ensure_student_role_allowed(actor)
    student: User | None = await get_user_by_id(session, student_id)

    if student is None or student.role != UserRole.STUDENT.value:
        raise NotFoundError()

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return student

    if actor.role == UserRole.STUDENT.value:
        if actor.id != student.id:
            raise NotFoundError()

        return student

    if actor.role == UserRole.PARENT.value:
        if not await guardian_has_active_link(session, actor.id, student.id):
            raise NotFoundError()

        return student

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not await student_linked_to_visible_branches(session, student.id, scope.visible):
        raise NotFoundError()

    return student


async def get_teacher_default_timezone(session: AsyncSession, teacher_id: UUID) -> str:
    """
    Определяет часовой пояс по умолчанию для отчёта преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        str: Часовой пояс филиала первой группы преподавателя или `UTC`.

    Notes:
        Используется, если в запросе не передан `tz`.

    Examples:
        >>> tz = await get_teacher_default_timezone(session, teacher_id)
    """
    statement: Any = (
        select(Branch.timezone)
        .join(Group, Group.branch_id == Branch.id)
        .join(GroupTeacher, GroupTeacher.group_id == Group.id)
        .where(GroupTeacher.teacher_id == teacher_id)
        .order_by(GroupTeacher.assigned_at)
        .limit(1)
    )
    result: Any = await session.execute(statement)
    timezone_name: str | None = result.scalar_one_or_none()

    return timezone_name or "UTC"


async def get_student_default_timezone(session: AsyncSession, student_id: UUID) -> str:
    """
    Определяет часовой пояс по умолчанию для отчёта студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        str: Часовой пояс филиала активной группы студента или `UTC`.

    Notes:
        При отсутствии активных групп используется `UTC`.

    Examples:
        >>> tz = await get_student_default_timezone(session, student_id)
    """

    statement: Any = (
        select(Branch.timezone)
        .join(Group, Group.branch_id == Branch.id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .order_by(GroupStudent.joined_at)
        .limit(1)
    )
    result: Any = await session.execute(statement)
    timezone_name: str | None = result.scalar_one_or_none()

    return timezone_name or "UTC"


async def get_branch_timezone_for_group(session: AsyncSession, group_id: UUID) -> str:
    """
    Возвращает часовой пояс филиала группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        str: Часовой пояс филиала группы.

    Raises:
        NotFoundError: Если группа или филиал не найдены.

    Notes:
        Используется часовым поясом по умолчанию для отчёта группы.

    Examples:
        >>> tz = await get_branch_timezone_for_group(session, group_id)
    """
    group: Group = await get_group_or_404(session, group_id)
    branch: Branch | None = await session.scalar(
        select(Branch).join(Group, Group.branch_id == Branch.id).where(Group.id == group.id)
    )

    if branch is None:
        raise NotFoundError()

    return branch.timezone


__all__ = [
    "get_analytics_branch",
    "get_analytics_group",
    "get_analytics_student",
    "get_analytics_teacher",
    "get_branch_timezone_for_group",
    "get_student_default_timezone",
    "get_teacher_default_timezone",
]
