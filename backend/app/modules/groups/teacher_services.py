"""
Сервисы шаблона расписания, преподавателей и ответственных группы.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    ForbiddenError,
    LessonFormat,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
    validate_url,
)
from app.modules.catalog import (
    CourseDelivery,
    get_course_or_404,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    VisibleBranches,
    ensure_branch_open,
    get_branch_by_id,
    resolve_visible_branches,
)

from .consts import GROUP_ACADEMIC_HEAD_ROLES
from .group_services import (
    build_group_response,
    build_schedule_slot_response,
    get_active_group_teachers,
    get_group_schedule_slots,
)
from .models import Group, GroupScheduleSlot, GroupTeacher
from .schemas import (
    AcademicHeadUpdateRequest,
    GroupResponse,
    GroupScheduleSlotResponse,
    GroupScheduleSlotsReplaceRequest,
    GroupTeacherAssignRequest,
    GroupTeacherResponse,
    RateCoefficientUpdateRequest,
)
from .utils import (
    format_local_time,
    parse_local_time,
)


async def replace_schedule_slots(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupScheduleSlotsReplaceRequest,
) -> list[GroupScheduleSlotResponse]:
    """
    Заменяет шаблон расписания группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Изменяемая группа.
        payload: Новый список слотов.

    Returns:
        list[GroupScheduleSlotResponse]: Новый шаблон расписания.

    Raises:
        UnprocessableError: Если время не входит в `allowed_start_times`,
            онлайн-курс получил офлайн-слот или некорректен URL.
        InvalidUrlError: Если `meeting_url` не прошёл валидацию.

    Notes:
        Длительность слота по умолчанию берётся из курса.

    Examples:
        >>> slots = await replace_schedule_slots(session, actor, group, payload)
    """
    course = await get_course_or_404(session, group.course_id)
    prepared: list[dict[str, Any]] = []

    for slot in payload.slots:
        start_time = parse_local_time(slot.starts_local_time)
        time_text: str = format_local_time(start_time)

        if course.allowed_start_times and time_text not in course.allowed_start_times:
            raise UnprocessableError(
                "Время начала не входит в допустимые времена курса.",
                code="start_time_not_allowed",
            )

        if course.delivery == CourseDelivery.ONLINE.value and slot.format.value != LessonFormat.ONLINE.value:
            raise UnprocessableError("Онлайн-курс требует онлайн-формат занятий.", code="online_format_required")

        meeting_url: str | None = validate_url(slot.meeting_url) if slot.meeting_url else None
        duration: int = slot.duration_minutes if slot.duration_minutes is not None else course.lesson_duration_minutes
        prepared.append(
            {
                "weekday": slot.weekday,
                "starts_local_time": start_time,
                "duration_minutes": duration,
                "format": slot.format.value,
                "location": slot.location,
                "meeting_url": meeting_url,
            }
        )

    await session.execute(delete(GroupScheduleSlot).where(GroupScheduleSlot.group_id == group.id))

    for item in prepared:
        session.add(GroupScheduleSlot(group_id=group.id, **item))

    await session.commit()
    await invalidate_public_catalog_cache()
    slots: list[GroupScheduleSlot] = await get_group_schedule_slots(session, group.id)

    return [build_schedule_slot_response(slot) for slot in slots]


async def assign_group_teacher(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupTeacherAssignRequest,
) -> GroupTeacherResponse:
    """
    Назначает преподавателя на группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Группа.
        payload: Преподаватель и признак основного.

    Returns:
        GroupTeacherResponse: Созданное назначение.

    Raises:
        ConflictError: Если филиал закрыт или преподаватель уже назначен.
        UnprocessableError: Если пользователь не преподаватель или не имеет
            доступа к филиалу группы.
        NotFoundError: Если преподаватель или филиал не найдены.

    Notes:
        При назначении основного преподавателя прежний основной снимается с роли
        (остаётся активным). Первый преподаватель группы становится основным.

    Examples:
        >>> assignment = await assign_group_teacher(session, actor, group, payload)
    """
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)
    teacher: User | None = await get_user_by_id(session, payload.teacher_id)

    if teacher is None:
        raise NotFoundError()

    if teacher.role != UserRole.TEACHER.value:
        raise UnprocessableError("Назначать в группу можно только преподавателя.", code="user_not_teacher")

    if not teacher.is_active:
        raise UnprocessableError("Преподаватель неактивен.", code="user_inactive")

    scope: VisibleBranches = await resolve_visible_branches(session, teacher)

    if group.branch_id not in scope.visible:
        raise UnprocessableError(
            "Преподаватель не имеет доступа к филиалу группы.",
            code="teacher_branch_access_required",
        )

    statement: Any = select(GroupTeacher.id).where(
        GroupTeacher.group_id == group.id,
        GroupTeacher.teacher_id == teacher.id,
        GroupTeacher.unassigned_at.is_(None),
    )
    result: Any = await session.execute(statement)

    if result.scalar_one_or_none() is not None:
        raise ConflictError("Преподаватель уже назначен на группу.", code="teacher_already_assigned")

    active_teachers: list[GroupTeacher] = await get_active_group_teachers(session, group.id)
    make_primary: bool = payload.is_primary or not active_teachers

    if make_primary:
        for item in active_teachers:
            item.is_primary = False

    assignment: GroupTeacher = GroupTeacher(
        group_id=group.id,
        teacher_id=teacher.id,
        is_primary=make_primary,
    )
    session.add(assignment)
    await session.commit()
    await session.refresh(assignment)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_TEACHER_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group",
        entity_id=group.id,
        details={
            "action": "assigned",
            "teacher_id": str(teacher.id),
            "is_primary": assignment.is_primary,
        },
    )

    return GroupTeacherResponse.model_validate(assignment)


async def unassign_group_teacher(
    session: AsyncSession,
    actor: User,
    group: Group,
    teacher_id: UUID,
) -> None:
    """
    Снимает активное назначение преподавателя с группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Группа.
        teacher_id: UUID преподавателя.

    Raises:
        NotFoundError: Если активное назначение не найдено.

    Notes:
        Запись не удаляется: выставляется `unassigned_at`, история сохраняется.

    Examples:
        >>> await unassign_group_teacher(session, actor, group, teacher_id)
    """
    statement: Any = select(GroupTeacher).where(
        GroupTeacher.group_id == group.id,
        GroupTeacher.teacher_id == teacher_id,
        GroupTeacher.unassigned_at.is_(None),
    )
    result: Any = await session.execute(statement)
    assignment: GroupTeacher | None = result.scalar_one_or_none()

    if assignment is None:
        raise NotFoundError()

    assignment.unassigned_at = datetime.now(UTC)
    await session.commit()
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_TEACHER_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group",
        entity_id=group.id,
        details={"action": "unassigned", "teacher_id": str(teacher_id)},
    )


async def set_group_academic_head(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: AcademicHeadUpdateRequest,
) -> GroupResponse:
    """
    Назначает или снимает завуча группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        group: Группа.
        payload: UUID нового завуча или `None`.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        ForbiddenError: Если роль актора не позволяет назначать завуча.
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не имеет роли `academic_head`.

    Notes:
        Снимать завуча можно, передав `academic_head_id = null`.

    Examples:
        >>> response = await set_group_academic_head(session, actor, group, payload)
    """
    allowed_roles: frozenset[str] = frozenset(role.value for role in GROUP_ACADEMIC_HEAD_ROLES)

    if actor.role not in allowed_roles:
        raise ForbiddenError()

    if payload.academic_head_id is not None:
        head: User | None = await get_user_by_id(session, payload.academic_head_id)

        if head is None:
            raise NotFoundError()

        if head.role != UserRole.ACADEMIC_HEAD.value:
            raise UnprocessableError(
                "Завучем может быть только пользователь с ролью academic_head.",
                code="invalid_academic_head",
            )

    previous_head_id: UUID | None = group.academic_head_id
    group.academic_head_id = payload.academic_head_id
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_ACADEMIC_HEAD_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group",
        entity_id=group.id,
        details={
            "previous_academic_head_id": str(previous_head_id) if previous_head_id is not None else None,
            "academic_head_id": str(group.academic_head_id) if group.academic_head_id is not None else None,
        },
    )

    return await build_group_response(session, group)


async def update_group_rate_coefficient(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: RateCoefficientUpdateRequest,
) -> GroupResponse:
    """
    Изменяет коэффициент ставки преподавателя для группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Группа.
        payload: Новый коэффициент.

    Returns:
        GroupResponse: Обновлённая группа.

    Notes:
        Коэффициент влияет только на ещё не начисленные занятия.

    Examples:
        >>> response = await update_group_rate_coefficient(session, actor, group, payload)
    """
    previous_coefficient: Any = group.rate_coefficient
    group.rate_coefficient = payload.rate_coefficient
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_RATE_COEFFICIENT_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group",
        entity_id=group.id,
        details={
            "previous_rate_coefficient": str(previous_coefficient),
            "rate_coefficient": str(group.rate_coefficient),
        },
    )

    return await build_group_response(session, group)


__all__ = [
    "assign_group_teacher",
    "replace_schedule_slots",
    "set_group_academic_head",
    "unassign_group_teacher",
    "update_group_rate_coefficient",
]
