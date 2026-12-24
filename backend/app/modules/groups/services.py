"""
Сервисы модуля groups: группы, расписание, преподаватели, зачисление и переводы.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    ForbiddenError,
    LessonFormat,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    validate_url,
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

from .consts import GROUP_ACADEMIC_HEAD_ROLES, GROUP_MANAGEMENT_ROLES
from .models import Group, GroupScheduleSlot, GroupStudent, GroupTeacher
from .schemas import (
    AcademicHeadUpdateRequest,
    ActiveGroupRef,
    ActiveTeacherRef,
    GroupCreateRequest,
    GroupEnrollRequest,
    GroupResponse,
    GroupScheduleSlotResponse,
    GroupScheduleSlotsReplaceRequest,
    GroupStatusChangeRequest,
    GroupStudentResponse,
    GroupTeacherAssignRequest,
    GroupTeacherResponse,
    GroupTransferRequest,
    GroupUpdateRequest,
    PublicGroupTeacherRef,
    PublicRecruitingGroupRef,
    PublicScheduleSlotRef,
    RateCoefficientUpdateRequest,
)
from .types import GroupStatus, GroupStudentStatus
from .utils import (
    apply_group_update_fields,
    ensure_transition_allowed,
    format_local_time,
    parse_local_time,
    validate_group_capacity_update,
    validate_group_update_dates,
)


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

    return await build_group_response(session, group)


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

    group.academic_head_id = payload.academic_head_id
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()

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
    group.rate_coefficient = payload.rate_coefficient
    await session.commit()
    await session.refresh(group)
    await invalidate_public_catalog_cache()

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


async def get_active_enrollment(
    session: AsyncSession,
    group_id: UUID,
    student_id: UUID,
) -> GroupStudent | None:
    """
    Возвращает активную запись студента в группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        student_id: UUID студента.

    Returns:
        GroupStudent | None: Активная запись или `None`.

    Notes:
        Используется при переводе, исключении и проверках дублей.

    Examples:
        >>> enrollment = await get_active_enrollment(session, group_id, student_id)
    """
    statement: Any = select(GroupStudent).where(
        GroupStudent.group_id == group_id,
        GroupStudent.student_id == student_id,
        GroupStudent.status == GroupStudentStatus.ACTIVE.value,
    )
    result: Any = await session.execute(statement)

    return cast(GroupStudent | None, result.scalar_one_or_none())


async def ensure_group_capacity(session: AsyncSession, group: Group) -> None:
    """
    Проверяет наличие свободного места в группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Проверяемая группа.

    Raises:
        ConflictError: С кодом `group_full`, если мест нет.

    Notes:
        Учитываются только активные записи студентов.

    Examples:
        >>> await ensure_group_capacity(session, group)
    """
    active_count: int = await count_active_group_students(session, group.id)

    if active_count >= group.capacity:
        raise ConflictError("В группе нет свободных мест.", code="group_full")


async def get_student_for_enrollment(session: AsyncSession, student_id: UUID) -> User:
    """
    Возвращает активного пользователя с ролью студента для зачисления.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        User: Найденный активный студент.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не студент или неактивен.

    Notes:
        Используется при зачислении и переводе.

    Examples:
        >>> student = await get_student_for_enrollment(session, student_id)
    """
    student: User | None = await get_user_by_id(session, student_id)

    if student is None:
        raise NotFoundError()

    if student.role != UserRole.STUDENT.value:
        raise UnprocessableError("Зачислять можно только студентов.", code="user_not_student")

    if not student.is_active:
        raise UnprocessableError("Студент неактивен.", code="user_inactive")

    return student


async def ensure_student_enrollment_rules(
    session: AsyncSession,
    group: Group,
    student_id: UUID,
) -> None:
    """
    Проверяет правила активного филиала и курса для зачисления студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Целевая группа.
        student_id: UUID студента.

    Raises:
        ConflictError: Если студент уже активен в другом филиале или в этом
            филиале на том же курсе.

    Notes:
        Студент может быть активен только в одном филиале и иметь не более
        одной активной записи на курс в филиале.

    Examples:
        >>> await ensure_student_enrollment_rules(session, group, student_id)
    """
    statement: Any = (
        select(Group.branch_id, Group.course_id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
    )
    result: Any = await session.execute(statement)
    rows: list[tuple[UUID, UUID]] = [(row[0], row[1]) for row in result.all()]

    for branch_id, course_id in rows:
        if branch_id != group.branch_id:
            raise ConflictError("Студент уже активен в другом филиале.", code="student_other_branch")

        if course_id == group.course_id:
            raise ConflictError(
                "Студент уже активен в группе этого курса в филиале.",
                code="student_already_enrolled",
            )


async def enroll_student_in_group(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupEnrollRequest,
) -> GroupStudentResponse:
    """
    Зачисляет студента в группу курса, открытую для набора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять группой.
        group: Целевая группа.
        payload: UUID студента.

    Returns:
        GroupStudentResponse: Созданная активная запись.

    Raises:
        ConflictError: Если филиал закрыт, группа не в наборе, мест нет,
            студент активен в другом филиале или на этом курсе.
        UnprocessableError: Если пользователь не активный студент.

    Notes:
        Зачисление доступно только в группу в статусе `recruiting`.

    Examples:
        >>> enrollment = await enroll_student_in_group(session, actor, group, payload)
    """
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)

    if group.status != GroupStatus.RECRUITING.value:
        raise ConflictError("Группа не открыта для набора.", code="group_not_active")

    await ensure_group_capacity(session, group)
    await get_student_for_enrollment(session, payload.student_id)
    await ensure_student_enrollment_rules(session, group, payload.student_id)
    enrollment: GroupStudent = GroupStudent(
        group_id=group.id,
        student_id=payload.student_id,
        status=GroupStudentStatus.ACTIVE.value,
        joined_at=datetime.now(UTC),
    )
    session.add(enrollment)
    await session.commit()
    await session.refresh(enrollment)
    await invalidate_public_catalog_cache()

    return GroupStudentResponse.model_validate(enrollment)


async def list_group_students(session: AsyncSession, group: Group) -> list[GroupStudentResponse]:
    """
    Возвращает все записи студентов группы с учётом истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа.

    Returns:
        list[GroupStudentResponse]: Записи студентов, упорядоченные по зачислению.

    Notes:
        Включает переведённых и исключённых студентов для сохранения истории.

    Examples:
        >>> students = await list_group_students(session, group)
    """
    statement: Any = select(GroupStudent).where(GroupStudent.group_id == group.id).order_by(GroupStudent.joined_at)
    result: Any = await session.execute(statement)
    enrollments: list[GroupStudent] = list(result.scalars().all())

    return [GroupStudentResponse.model_validate(enrollment) for enrollment in enrollments]


async def ensure_student_transfer_rules(
    session: AsyncSession,
    source_enrollment: GroupStudent,
    target_group: Group,
) -> None:
    """
    Проверяет отсутствие других активных записей студента при переводе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        source_enrollment: Переводимая активная запись.
        target_group: Целевая группа.

    Raises:
        ConflictError: Если студент активен в другом филиале или уже активен
            в целевом филиале на том же курсе.

    Notes:
        Текущая переводимая запись исключается из проверки.

    Examples:
        >>> await ensure_student_transfer_rules(session, source_enrollment, target_group)
    """
    statement: Any = (
        select(Group.branch_id, Group.course_id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == source_enrollment.student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            GroupStudent.id != source_enrollment.id,
        )
    )
    result: Any = await session.execute(statement)
    rows: list[tuple[UUID, UUID]] = [(row[0], row[1]) for row in result.all()]

    for branch_id, course_id in rows:
        if branch_id != target_group.branch_id:
            raise ConflictError("Студент уже активен в другом филиале.", code="student_other_branch")

        if course_id == target_group.course_id:
            raise ConflictError(
                "Студент уже активен в группе этого курса в целевом филиале.",
                code="student_already_enrolled",
            )


async def transfer_student_between_groups(
    session: AsyncSession,
    actor: User,
    group: Group,
    student_id: UUID,
    payload: GroupTransferRequest,
) -> GroupStudentResponse:
    """
    Переводит студента из группы в группу другого филиала того же курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять исходной группой.
        group: Исходная группа.
        student_id: UUID студента.
        payload: UUID целевой группы.

    Returns:
        GroupStudentResponse: Новая активная запись в целевой группе.

    Raises:
        NotFoundError: Если активная запись или целевая группа не найдены.
        ConflictError: Если целевая группа того же филиала/курса, закрыта,
            не активна или заполнена.

    Notes:
        В одной транзакции исходная запись получает статус `transferred`
        с `left_at`, создаётся новая запись в целевой группе. История и абонемент
        сохраняются.

    Examples:
        >>> enrollment = await transfer_student_between_groups(session, actor, group, student_id, payload)
    """
    source_enrollment: GroupStudent | None = await get_active_enrollment(session, group.id, student_id)

    if source_enrollment is None:
        raise NotFoundError()

    target: Group = await get_group_or_404(session, payload.target_group_id)

    if target.id == group.id:
        raise UnprocessableError("Нельзя перевести студента в ту же группу.", code="transfer_same_group")

    if target.branch_id == group.branch_id:
        raise ConflictError("Перевод возможен только в другой филиал.", code="transfer_same_branch")

    if target.course_id != group.course_id:
        raise ConflictError("Перевод возможен только на тот же курс.", code="transfer_course_mismatch")

    target_branch = await get_branch_by_id(session, target.branch_id)

    if target_branch is None:
        raise NotFoundError()

    ensure_branch_open(target_branch)

    if target.status not in {GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value}:
        raise ConflictError("Целевая группа не активна и не в наборе.", code="group_not_active")

    await ensure_group_capacity(session, target)
    await ensure_student_transfer_rules(session, source_enrollment, target)
    now: datetime = datetime.now(UTC)
    source_enrollment.status = GroupStudentStatus.TRANSFERRED.value
    source_enrollment.left_at = now
    await session.flush()
    new_enrollment: GroupStudent = GroupStudent(
        group_id=target.id,
        student_id=student_id,
        status=GroupStudentStatus.ACTIVE.value,
        joined_at=now,
    )
    session.add(new_enrollment)
    await session.commit()
    await session.refresh(new_enrollment)
    await invalidate_public_catalog_cache()

    return GroupStudentResponse.model_validate(new_enrollment)


async def drop_student_from_group(
    session: AsyncSession,
    actor: User,
    group: Group,
    student_id: UUID,
) -> GroupStudentResponse:
    """
    Исключает студента из группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять группой.
        group: Группа.
        student_id: UUID студента.

    Returns:
        GroupStudentResponse: Запись со статусом `dropped`.

    Raises:
        NotFoundError: Если активная запись студента в группе не найдена.

    Notes:
        Запись сохраняется в истории со статусом `dropped` и `left_at`.

    Examples:
        >>> enrollment = await drop_student_from_group(session, actor, group, student_id)
    """
    enrollment: GroupStudent | None = await get_active_enrollment(session, group.id, student_id)

    if enrollment is None:
        raise NotFoundError()

    enrollment.status = GroupStudentStatus.DROPPED.value
    enrollment.left_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(enrollment)
    await invalidate_public_catalog_cache()

    return GroupStudentResponse.model_validate(enrollment)


__all__ = [
    "assign_group_teacher",
    "build_group_response",
    "build_schedule_slot_response",
    "change_group_status",
    "count_active_group_students",
    "create_group",
    "drop_student_from_group",
    "enroll_student_in_group",
    "ensure_group_can_be_cancelled",
    "ensure_group_can_be_public",
    "ensure_group_capacity",
    "ensure_student_enrollment_rules",
    "ensure_student_transfer_rules",
    "get_active_enrollment",
    "get_active_group_refs",
    "get_active_group_teachers",
    "get_active_teacher_refs",
    "get_group_or_404",
    "get_group_schedule_slots",
    "get_manageable_group",
    "get_public_course_teacher_ids",
    "get_student_for_enrollment",
    "get_visible_group",
    "group_teacher_is_active",
    "list_group_students",
    "list_groups_for_actor",
    "list_public_group_teacher_refs",
    "list_public_recruiting_groups",
    "prepare_group_activation",
    "replace_schedule_slots",
    "set_group_academic_head",
    "transfer_student_between_groups",
    "unassign_group_teacher",
    "update_group",
    "update_group_rate_coefficient",
]
