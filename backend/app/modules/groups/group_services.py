"""
Сервисы управления группами и их жизненным циклом.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
)
from app.modules.catalog import (
    CourseDelivery,
    CourseStatus,
    get_course_or_404,
    get_course_plan_items,
    get_latest_plan_version_number,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    VisibleBranches,
    ensure_branch_open,
    get_branch_by_id,
    get_manageable_branch,
    is_branch_closed,
    resolve_visible_branches,
)

from .consts import GROUP_MANAGEMENT_ROLES
from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher
from .schemas import (
    GroupCreateRequest,
    GroupResponse,
    GroupScheduleSlotResponse,
    GroupStatusChangeRequest,
    GroupTeacherResponse,
    GroupUpdateRequest,
)
from .types import GroupStatus, GroupStudentStatus
from .utils import (
    apply_group_update_fields,
    ensure_transition_allowed,
    format_local_time,
    validate_group_capacity_update,
    validate_group_update_dates,
)


async def get_group_or_404(session: AsyncSession, group_id: UUID) -> Group:
    """
    Возвращает группу по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        Group: Найденная группа.

    Raises:
        NotFoundError: Если группа не существует.

    Notes:
        Используется внутренними сервисами и проверками прав.

    Examples:
        >>> group = await get_group_or_404(session, group_id)
    """
    statement: Any = select(Group).where(Group.id == group_id)
    result: Any = await session.execute(statement)
    group: Group | None = result.scalar_one_or_none()

    if group is None:
        raise NotFoundError()

    return group


async def group_teacher_is_active(session: AsyncSession, group_id: UUID, teacher_id: UUID) -> bool:
    """
    Проверяет, назначен ли преподаватель на группу активно.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        teacher_id: UUID преподавателя.

    Returns:
        bool: `True`, если есть активное назначение (`unassigned_at IS NULL`).

    Notes:
        Используется для разграничения видимости групп преподавателем.

    Examples:
        >>> active = await group_teacher_is_active(session, group_id, teacher_id)
    """
    statement: Any = (
        select(GroupTeacher.id)
        .where(
            GroupTeacher.group_id == group_id,
            GroupTeacher.teacher_id == teacher_id,
            GroupTeacher.unassigned_at.is_(None),
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def get_active_group_teachers(session: AsyncSession, group_id: UUID) -> list[GroupTeacher]:
    """
    Возвращает активные назначения преподавателей на группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        list[GroupTeacher]: Активные назначения, упорядоченные по дате назначения.

    Notes:
        Снятые преподаватели (`unassigned_at != null`) не включаются.

    Examples:
        >>> teachers = await get_active_group_teachers(session, group_id)
    """
    statement: Any = (
        select(GroupTeacher)
        .where(GroupTeacher.group_id == group_id, GroupTeacher.unassigned_at.is_(None))
        .order_by(GroupTeacher.assigned_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_group_schedule_slots(session: AsyncSession, group_id: UUID) -> list[GroupScheduleSlot]:
    """
    Возвращает шаблон расписания группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        list[GroupScheduleSlot]: Слоты, упорядоченные по дню и времени начала.

    Notes:
        Используется для отображения группы и генерации занятий.

    Examples:
        >>> slots = await get_group_schedule_slots(session, group_id)
    """
    statement: Any = (
        select(GroupScheduleSlot)
        .where(GroupScheduleSlot.group_id == group_id)
        .order_by(GroupScheduleSlot.weekday, GroupScheduleSlot.starts_local_time)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


def build_schedule_slot_response(slot: GroupScheduleSlot) -> GroupScheduleSlotResponse:
    """
    Собирает DTO слота шаблона расписания.

    Args:
        slot: ORM-модель слота.

    Returns:
        GroupScheduleSlotResponse: DTO с временем в формате HH:MM.

    Notes:
        Используется в ответах группы и при замене расписания.

    Examples:
        >>> response = build_schedule_slot_response(slot)
    """
    return GroupScheduleSlotResponse(
        id=slot.id,
        group_id=slot.group_id,
        weekday=slot.weekday,
        starts_local_time=format_local_time(slot.starts_local_time),
        duration_minutes=slot.duration_minutes,
        format=slot.format,
        location=slot.location,
        meeting_url=slot.meeting_url,
    )


async def build_group_response(session: AsyncSession, group: Group) -> GroupResponse:
    """
    Собирает детальное представление группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: ORM-модель группы.

    Returns:
        GroupResponse: Группа с активными преподавателями и шаблоном расписания.

    Notes:
        Используется всеми эндпоинтами групп для единообразного ответа.

    Examples:
        >>> response = await build_group_response(session, group)
    """
    slots: list[GroupScheduleSlot] = await get_group_schedule_slots(session, group.id)
    teachers: list[GroupTeacher] = await get_active_group_teachers(session, group.id)
    return GroupResponse(
        id=group.id,
        course_id=group.course_id,
        branch_id=group.branch_id,
        title=group.title,
        status=GroupStatus(group.status),
        start_date=group.start_date,
        end_date=group.end_date,
        capacity=group.capacity,
        rate_coefficient=group.rate_coefficient,
        plan_version=group.plan_version,
        academic_head_id=group.academic_head_id,
        is_public=group.is_public,
        cancellation_reason=group.cancellation_reason,
        created_at=group.created_at,
        updated_at=group.updated_at,
        schedule_slots=[build_schedule_slot_response(slot) for slot in slots],
        teachers=[GroupTeacherResponse.model_validate(teacher) for teacher in teachers],
    )


async def list_groups_for_actor(session: AsyncSession, actor: User) -> list[Group]:
    """
    Возвращает группы, видимые пользователю с учётом роли и филиалов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник.

    Returns:
        list[Group]: Видимые группы в порядке создания.

    Notes:
        Администратор с `has_all_branches` видит все группы; завуч — свои группы;
        преподаватель — группы с активным назначением; директор/менеджер — группы
        видимых филиалов.

    Examples:
        >>> groups = await list_groups_for_actor(session, actor)
    """

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        statement: Any = select(Group).order_by(Group.created_at.desc())
        result: Any = await session.execute(statement)
        return list(result.scalars().all())

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        statement = select(Group).where(Group.academic_head_id == actor.id).order_by(Group.created_at.desc())
        result = await session.execute(statement)
        return list(result.scalars().all())

    if actor.role == UserRole.TEACHER.value:
        statement = (
            select(Group)
            .join(GroupTeacher, GroupTeacher.group_id == Group.id)
            .where(GroupTeacher.teacher_id == actor.id, GroupTeacher.unassigned_at.is_(None))
            .order_by(Group.created_at.desc())
        )
        result = await session.execute(statement)
        return list(result.scalars().unique().all())

    if actor.role not in {UserRole.ADMIN.value, UserRole.DIRECTOR.value, UserRole.MANAGER.value}:
        return []

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.visible:
        return []

    statement = select(Group).where(Group.branch_id.in_(scope.visible)).order_by(Group.created_at.desc())
    result = await session.execute(statement)

    return list(result.scalars().all())


async def get_visible_group(session: AsyncSession, actor: User, group_id: UUID) -> Group:
    """
    Возвращает группу, если она видима пользователю, иначе выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник.
        group_id: UUID группы.

    Returns:
        Group: Видимая группа.

    Raises:
        NotFoundError: Если группа не существует или не входит в видимую область.
        ForbiddenError: Если роль не имеет доступа к группам.

    Notes:
        Чужая группа завучу/преподавателю неразличима с несуществующей (`404`).

    Examples:
        >>> group = await get_visible_group(session, actor, group_id)
    """
    group: Group = await get_group_or_404(session, group_id)

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return group

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        if group.academic_head_id != actor.id:
            raise NotFoundError()

        return group

    if actor.role == UserRole.TEACHER.value:
        if not await group_teacher_is_active(session, group.id, actor.id):
            raise NotFoundError()

        return group

    if actor.role not in {
        UserRole.ADMIN.value,
        UserRole.DIRECTOR.value,
        UserRole.MANAGER.value,
    }:
        raise ForbiddenError()

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if group.branch_id not in scope.visible:
        raise NotFoundError()

    return group


async def get_manageable_group(session: AsyncSession, actor: User, group_id: UUID) -> Group:
    """
    Возвращает группу для изменения с проверкой роли и доступа к филиалу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group_id: UUID группы.

    Returns:
        Group: Группа с доступом на изменение.

    Raises:
        NotFoundError: Если группа не видима пользователю.
        ForbiddenError: Если роль или уровень доступа не позволяют изменять группу.

    Notes:
        Изменять группы могут администратор, директор и завуч (только свои группы)
        при наличии `manage`-доступа к филиалу.

    Examples:
        >>> group = await get_manageable_group(session, actor, group_id)
    """
    group: Group = await get_visible_group(session, actor, group_id)

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return group

    allowed_roles: frozenset[str] = frozenset(role.value for role in GROUP_MANAGEMENT_ROLES)

    if actor.role not in allowed_roles:
        raise ForbiddenError()

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if group.branch_id not in scope.manageable:
        raise ForbiddenError()

    if actor.role == UserRole.ACADEMIC_HEAD.value and group.academic_head_id != actor.id:
        raise NotFoundError()

    return group


async def create_group(
    session: AsyncSession,
    actor: User,
    payload: GroupCreateRequest,
) -> GroupResponse:
    """
    Создаёт новую группу в статусе `draft`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или завуч.
        payload: Параметры новой группы.

    Returns:
        GroupResponse: Созданная группа.

    Raises:
        NotFoundError: Если курс, филиал или завуч не найдены.
        ForbiddenError: Если нет прав управления филиалом.
        ConflictError: Если филиал закрыт (код `branch_closed`).
        UnprocessableError: Если онлайн-курс в офлайн-филиале, неверный завуч
            или публичность при статусе `draft`.

    Notes:
        Для онлайн-курса требуется онлайн-филиал (`is_online=True`).

    Examples:
        >>> group = await create_group(session, actor, payload)
    """
    branch = await get_manageable_branch(session, actor, payload.branch_id)
    ensure_branch_open(branch)
    course = await get_course_or_404(session, payload.course_id)

    if course.delivery == CourseDelivery.ONLINE.value and not branch.is_online:
        raise UnprocessableError("Онлайн-курс требует онлайн-филиала.", code="online_branch_required")

    if payload.is_public:
        raise UnprocessableError(
            "Публичная группа должна быть в статусе recruiting.",
            code="group_public_requires_recruiting",
        )

    academic_head_id: UUID | None = payload.academic_head_id

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        academic_head_id = actor.id

    if academic_head_id is not None:
        head: User | None = await get_user_by_id(session, academic_head_id)

        if head is None:
            raise NotFoundError()

        if head.role != UserRole.ACADEMIC_HEAD.value:
            raise UnprocessableError(
                "Завучем может быть только пользователь с ролью academic_head.", code="invalid_academic_head"
            )

    group: Group = Group(
        course_id=course.id,
        branch_id=branch.id,
        title=payload.title.strip(),
        status=GroupStatus.DRAFT.value,
        start_date=payload.start_date,
        end_date=payload.end_date,
        capacity=payload.capacity,
        rate_coefficient=payload.rate_coefficient,
        academic_head_id=academic_head_id,
        is_public=False,
    )
    session.add(group)
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_CREATED,
        actor_id=actor.id,
        branch_id=branch.id,
        entity_type="group",
        entity_id=group.id,
        details={"status": group.status, "course_id": str(course.id)},
    )

    return await build_group_response(session, group)


async def update_group(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupUpdateRequest,
) -> GroupResponse:
    """
    Частично обновляет группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Изменяемая группа.
        payload: Изменяемые поля группы.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        ConflictError: Если вместимость меньше числа активных студентов
            или группа не готова к публичности.
        UnprocessableError: Если нарушен порядок дат или публичность не для recruiting.

    Notes:
        Изменение группы инвалидирует кэш публичного каталога.

    Examples:
        >>> response = await update_group(session, actor, group, payload)
    """
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    validate_group_update_dates(group, updates)

    if "capacity" in updates and updates["capacity"] is not None:
        active_count: int = await count_active_group_students(session, group.id)
        validate_group_capacity_update(int(updates["capacity"]), active_count)

    if updates.get("is_public") is True:
        await ensure_group_can_be_public(session, group)

    apply_group_update_fields(group, updates)
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()

    return await build_group_response(session, group)


async def ensure_group_can_be_public(session: AsyncSession, group: Group) -> None:
    """
    Проверяет условия публичности группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Проверяемая группа.

    Raises:
        UnprocessableError: Если группа не в статусе `recruiting`.
        ConflictError: Если курс или филиал не публичны/закрыты.

    Notes:
        Публичная группа требует статус `recruiting`, публичный опубликованный
        курс и открытый публичный филиал.

    Examples:
        >>> await ensure_group_can_be_public(session, group)
    """

    if group.status != GroupStatus.RECRUITING.value:
        raise UnprocessableError(
            "Публичной может быть только группа в наборе (recruiting).",
            code="group_public_requires_recruiting",
        )

    course = await get_course_or_404(session, group.course_id)
    branch = await get_branch_by_id(session, group.branch_id)

    if (
        course.status != CourseStatus.PUBLISHED.value
        or not course.is_public
        or branch is None
        or not branch.is_public
        or is_branch_closed(branch)
    ):
        raise ConflictError("Курс или филиал не готовы к публичному показу группы.", code="group_not_public_ready")


async def prepare_group_activation(session: AsyncSession, group: Group) -> None:
    """
    Проверяет условия запуска группы и фиксирует версию плана.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Запускаемая группа.

    Raises:
        ConflictError: Если нет активного преподавателя или плана курса.

    Notes:
        Фиксирует `plan_version` по последней опубликованной версии плана
        (или 1, если версии ещё не публиковались).

    Examples:
        >>> await prepare_group_activation(session, group)
    """
    teachers: list[GroupTeacher] = await get_active_group_teachers(session, group.id)

    if not teachers:
        raise ConflictError("Для запуска группы нужен преподаватель.", code="group_teacher_required")

    plan_items = await get_course_plan_items(session, group.course_id)

    if not plan_items:
        raise ConflictError("Для запуска группы нужен план курса.", code="group_plan_required")

    version_number: int | None = await get_latest_plan_version_number(session, group.course_id)
    group.plan_version = version_number if version_number is not None else 1

    from app.modules.schedule import ensure_group_lessons_generated

    await ensure_group_lessons_generated(session, group)


async def ensure_group_can_be_cancelled(session: AsyncSession, group: Group, current: GroupStatus) -> None:
    """
    Проверяет допустимость отмены группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Отменяемая группа.
        current: Текущий статус группы.

    Raises:
        ConflictError: Если активная группа уже имеет проведённые занятия.

    Notes:
        Активную группу с занятием в статусе `held` отменить нельзя.

    Examples:
        >>> await ensure_group_can_be_cancelled(session, group, current)
    """

    if current != GroupStatus.ACTIVE:
        return

    from app.modules.schedule import group_has_held_lessons

    if await group_has_held_lessons(session, group.id):
        raise ConflictError(
            "Активную группу с проведёнными занятиями нельзя отменить.",
            code="group_has_held_lessons",
        )


async def change_group_status(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupStatusChangeRequest,
) -> GroupResponse:
    """
    Меняет статус группы с проверкой допустимых переходов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменять группу.
        group: Изменяемая группа.
        payload: Целевой статус и причина отмены.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        ConflictError: При недопустимом переходе, отсутствии преподавателя/плана,
            наличии проведённых занятий при отмене активной группы.

    Notes:
        Переход `recruiting → active` требует активного преподавателя и непустого
        плана курса; фиксирует `plan_version`. При выходе из `recruiting`
        флаг `is_public` сбрасывается.

    Examples:
        >>> response = await change_group_status(session, actor, group, payload)
    """
    current: GroupStatus = GroupStatus(group.status)
    target: GroupStatus = payload.status

    if target == current:
        return await build_group_response(session, group)

    ensure_transition_allowed(current, target)

    if target == GroupStatus.ACTIVE:
        await prepare_group_activation(session, group)

    if target == GroupStatus.CANCELLED:
        await ensure_group_can_be_cancelled(session, group, current)
        group.cancellation_reason = payload.reason

    if target != GroupStatus.RECRUITING:
        group.is_public = False

    group.status = target.value
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.GROUP_STATUS_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group",
        entity_id=group.id,
        details={"status_from": current.value, "status_to": target.value},
    )

    return await build_group_response(session, group)


async def count_active_group_students(session: AsyncSession, group_id: UUID) -> int:
    """
    Считает активных студентов группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        int: Количество записей со статусом `active`.

    Notes:
        Используется для проверки вместимости при зачислении и переводе.

    Examples:
        >>> count = await count_active_group_students(session, group_id)
    """
    statement: Any = (
        select(func.count())
        .select_from(GroupStudent)
        .where(
            GroupStudent.group_id == group_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
    )
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


__all__ = [
    "build_group_response",
    "build_schedule_slot_response",
    "change_group_status",
    "count_active_group_students",
    "create_group",
    "ensure_group_can_be_cancelled",
    "ensure_group_can_be_public",
    "get_active_group_teachers",
    "get_group_or_404",
    "get_group_schedule_slots",
    "get_manageable_group",
    "get_visible_group",
    "group_teacher_is_active",
    "list_groups_for_actor",
    "prepare_group_activation",
    "update_group",
]
