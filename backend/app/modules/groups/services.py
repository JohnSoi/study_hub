"""
Публичные сервисы модуля groups для чтения сведений о группах и преподавателях.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher
from .schemas import (
    ActiveGroupRef,
    ActiveTeacherRef,
    PublicGroupTeacherRef,
    PublicRecruitingGroupRef,
    PublicScheduleSlotRef,
)
from .types import GroupStatus, GroupStudentStatus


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


async def list_public_recruiting_groups(session: AsyncSession) -> list[PublicRecruitingGroupRef]:
    """
    Возвращает публичные группы в наборе с расписанием и числом активных студентов.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicRecruitingGroupRef]: Группы со статусом `recruiting` и `is_public=True`.

    Notes:
        Проверка публичности курса и открытости филиала выполняется публичным
        модулем через сервисы catalog и organization.

    Examples:
        >>> groups = await list_public_recruiting_groups(session)
    """
    statement: Any = (
        select(Group)
        .where(Group.status == GroupStatus.RECRUITING.value, Group.is_public.is_(True))
        .order_by(Group.start_date, Group.title)
    )
    result: Any = await session.execute(statement)
    groups: list[Group] = list(result.scalars().all())

    if not groups:
        return []

    group_ids: list[UUID] = [group.id for group in groups]
    slots_stmt: Any = (
        select(GroupScheduleSlot)
        .where(GroupScheduleSlot.group_id.in_(group_ids))
        .order_by(GroupScheduleSlot.weekday, GroupScheduleSlot.starts_local_time)
    )
    slots_result: Any = await session.execute(slots_stmt)
    slots_by_group: dict[UUID, list[PublicScheduleSlotRef]] = {}

    for slot in slots_result.scalars().all():
        slots_by_group.setdefault(slot.group_id, []).append(PublicScheduleSlotRef.model_validate(slot))

    counts_stmt: Any = (
        select(GroupStudent.group_id, func.count())
        .where(
            GroupStudent.group_id.in_(group_ids),
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .group_by(GroupStudent.group_id)
    )
    counts_result: Any = await session.execute(counts_stmt)
    counts: dict[UUID, int] = {row[0]: int(row[1]) for row in counts_result.all()}
    refs: list[PublicRecruitingGroupRef] = [
        PublicRecruitingGroupRef(
            id=group.id,
            course_id=group.course_id,
            branch_id=group.branch_id,
            title=group.title,
            start_date=group.start_date,
            capacity=group.capacity,
            active_students_count=counts.get(group.id, 0),
            slots=slots_by_group.get(group.id, []),
        )
        for group in groups
    ]

    return refs


async def get_public_course_teacher_ids(session: AsyncSession, course_id: UUID) -> frozenset[UUID]:
    """
    Возвращает UUID преподавателей активных наборов и групп курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        frozenset[UUID]: UUID преподавателей с активными назначениями.

    Notes:
        Учитываются группы курса в статусах `recruiting` и `active`.

    Examples:
        >>> teacher_ids = await get_public_course_teacher_ids(session, course_id)
    """
    statuses: tuple[str, ...] = (GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value)
    statement: Any = (
        select(GroupTeacher.teacher_id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(
            Group.course_id == course_id,
            Group.status.in_(statuses),
            GroupTeacher.unassigned_at.is_(None),
        )
        .distinct()
    )
    result: Any = await session.execute(statement)

    return frozenset(result.scalars().all())


async def list_public_group_teacher_refs(session: AsyncSession) -> list[PublicGroupTeacherRef]:
    """
    Возвращает активные назначения преподавателей в публичных наборах и группах.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicGroupTeacherRef]: Ссылки с преподавателем, филиалом и группой.

    Notes:
        Публичный модуль дополнительно фильтрует только открытые публичные филиалы.

    Examples:
        >>> refs = await list_public_group_teacher_refs(session)
    """
    statuses: tuple[str, ...] = (GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value)
    statement: Any = (
        select(GroupTeacher.teacher_id, Group.branch_id, Group.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(
            Group.is_public.is_(True),
            Group.status.in_(statuses),
            GroupTeacher.unassigned_at.is_(None),
        )
        .distinct()
    )
    result: Any = await session.execute(statement)
    refs: list[PublicGroupTeacherRef] = [
        PublicGroupTeacherRef(teacher_id=row[0], branch_id=row[1], group_id=row[2]) for row in result.all()
    ]

    return refs


__all__ = [
    "get_active_group_refs",
    "get_active_teacher_refs",
    "get_public_course_teacher_ids",
    "list_public_group_teacher_refs",
    "list_public_recruiting_groups",
]
