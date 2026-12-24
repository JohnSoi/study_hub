"""
Публичные сервисы модуля groups для чтения сведений о группах и преподавателях.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Group, GroupTeacher
from .schemas import ActiveGroupRef, ActiveTeacherRef
from .types import GroupStatus


async def get_active_group_refs(session: AsyncSession, branch_id: UUID) -> list[ActiveGroupRef]:
    """
    Возвращает активные группы филиала (статусы `recruiting` и `active`).

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        list[ActiveGroupRef]: Краткие ссылки на активные группы филиала.

    Notes:
        Используется модулем organization для проверки блокировки закрытия филиала.

    Examples:
        >>> groups = await get_active_group_refs(session, branch_id)
    """
    active_statuses: tuple[str, ...] = (GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value)
    statement: Any = (
        select(Group).where(Group.branch_id == branch_id, Group.status.in_(active_statuses)).order_by(Group.title)
    )
    result: Any = await session.execute(statement)
    groups: list[Group] = list(result.scalars().all())
    refs: list[ActiveGroupRef] = [
        ActiveGroupRef(id=group.id, title=group.title, status=GroupStatus(group.status)) for group in groups
    ]

    return refs


async def get_active_teacher_refs(session: AsyncSession, branch_id: UUID) -> list[ActiveTeacherRef]:
    """
    Возвращает активные назначения преподавателей в группах филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        list[ActiveTeacherRef]: Активные назначения (`unassigned_at IS NULL`).

    Notes:
        Используется модулем organization для проверки блокировки закрытия филиала
        и формирования деталей ошибки `branch_has_active_resources`.

    Examples:
        >>> teachers = await get_active_teacher_refs(session, branch_id)
    """
    statement: Any = (
        select(GroupTeacher)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(Group.branch_id == branch_id, GroupTeacher.unassigned_at.is_(None))
        .order_by(GroupTeacher.assigned_at)
    )
    result: Any = await session.execute(statement)
    assignments: list[GroupTeacher] = list(result.scalars().all())
    refs: list[ActiveTeacherRef] = [
        ActiveTeacherRef(
            id=assignment.id,
            group_id=assignment.group_id,
            teacher_id=assignment.teacher_id,
        )
        for assignment in assignments
    ]

    return refs


__all__ = ["get_active_group_refs", "get_active_teacher_refs"]
