"""
Сервисы создания, отмены и просмотра отработок.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core import (
    AuditEvent,
    ConflictError,
    ForbiddenError,
    UserRole,
    log_audit,
    record_makeup_result,
)
from app.modules.catalog import (
    CoursePlanItem,
)
from app.modules.groups import (
    Group,
    get_group_or_404,
)
from app.modules.identity import User
from app.modules.notifications import add_outbox_event
from app.modules.organization import (
    VisibleBranches,
    resolve_visible_branches,
)
from app.modules.schedule import (
    Lesson,
    get_lesson_or_404,
)

from .attendance_services import (
    get_active_ward_ids,
    get_attendance_or_404,
)
from .consts import (
    MAKEUP_BOOKED_EVENT_TYPE,
    MAKEUP_BOOKED_STATUS,
    MAKEUP_CANCELLED_EVENT_TYPE,
    MAKEUP_CANCELLED_STATUS,
)
from .makeup_availability import (
    authorize_makeup_student_actor,
    ensure_missed_attendance_status,
    get_makeup_booking_or_404,
    get_missed_attendance_context,
    load_makeup_target,
    validate_makeup_slot_conditions,
    validate_makeup_topic_and_time,
)
from .models import Attendance, MakeupBooking
from .schemas import (
    MakeupCreateRequest,
    MakeupResponse,
)
from .types import MakeupStatus
from .utils import (
    is_makeup_cancel_late,
)


async def load_makeup_references(
    session: AsyncSession,
    bookings: list[MakeupBooking],
) -> tuple[
    dict[UUID, Attendance],
    dict[UUID, Lesson],
    dict[UUID, Group],
    dict[UUID, CoursePlanItem],
]:
    """
    Пакетно загружает связанные сущности для ответов по отработкам.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        bookings: Непустой список записей на отработку.

    Returns:
        tuple: Словари отметок, занятий, групп и тем плана.

    Notes:
        Предотвращает N+1 запросы при сборке очереди и списков отработок.

    Examples:
        >>> maps = await load_makeup_references(session, bookings)
    """
    attendance_ids: set[UUID] = {booking.missed_attendance_id for booking in bookings}
    attendance_result: Any = await session.execute(select(Attendance).where(Attendance.id.in_(attendance_ids)))
    attendance_map: dict[UUID, Attendance] = {item.id: item for item in attendance_result.scalars().all()}
    lesson_ids: set[UUID] = {booking.target_lesson_id for booking in bookings}
    lesson_ids.update(attendance_map[item.missed_attendance_id].lesson_id for item in bookings)
    lesson_result: Any = await session.execute(select(Lesson).where(Lesson.id.in_(lesson_ids)))
    lesson_map: dict[UUID, Lesson] = {lesson.id: lesson for lesson in lesson_result.scalars().all()}
    group_ids: set[UUID] = {lesson.group_id for lesson in lesson_map.values()}
    group_result: Any = await session.execute(select(Group).where(Group.id.in_(group_ids)))
    group_map: dict[UUID, Group] = {group.id: group for group in group_result.scalars().all()}
    plan_item_ids: set[UUID] = {lesson.plan_item_id for lesson in lesson_map.values()}
    plan_result: Any = await session.execute(select(CoursePlanItem).where(CoursePlanItem.id.in_(plan_item_ids)))
    plan_map: dict[UUID, CoursePlanItem] = {item.id: item for item in plan_result.scalars().all()}

    return attendance_map, lesson_map, group_map, plan_map


async def build_makeup_responses(
    session: AsyncSession,
    bookings: list[MakeupBooking],
) -> list[MakeupResponse]:
    """
    Собирает DTO записей на отработку с названиями групп и тем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        bookings: Записи на отработку.

    Returns:
        list[MakeupResponse]: Представления записей в переданном порядке.

    Notes:
        Связанные сущности загружаются пакетно.

    Examples:
        >>> responses = await build_makeup_responses(session, bookings)
    """

    if not bookings:
        return []

    attendance_map, lesson_map, group_map, plan_map = await load_makeup_references(session, bookings)
    responses: list[MakeupResponse] = []

    for booking in bookings:
        attendance: Attendance = attendance_map[booking.missed_attendance_id]
        missed_lesson: Lesson = lesson_map[attendance.lesson_id]
        target_lesson: Lesson = lesson_map[booking.target_lesson_id]
        missed_group: Group = group_map[missed_lesson.group_id]
        target_group: Group = group_map[target_lesson.group_id]
        responses.append(
            MakeupResponse(
                id=booking.id,
                missed_attendance_id=booking.missed_attendance_id,
                missed_lesson_id=missed_lesson.id,
                missed_group_id=missed_group.id,
                missed_group_title=missed_group.title,
                missed_topic_title=plan_map[missed_lesson.plan_item_id].title,
                target_lesson_id=target_lesson.id,
                target_group_id=target_group.id,
                target_group_title=target_group.title,
                target_topic_title=plan_map[target_lesson.plan_item_id].title,
                target_starts_at=target_lesson.starts_at,
                target_ends_at=target_lesson.ends_at,
                student_id=booking.student_id,
                status=MakeupStatus(booking.status),
                created_at=booking.created_at,
                updated_at=booking.updated_at,
                cancelled_at=booking.cancelled_at,
            )
        )

    return responses


async def create_makeup_booking(
    session: AsyncSession,
    actor: User,
    payload: MakeupCreateRequest,
) -> MakeupResponse:
    """
    Создаёт запись студента на отработку пропущенного занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, родитель или завуч группы пропуска.
        payload: Отметка пропуска и целевое занятие.

    Returns:
        MakeupResponse: Созданная запись в статусе `booked`.

    Raises:
        NotFoundError: Если отметка или целевое занятие не найдены/недоступны.
        ConflictError: Если пропуск не подходит, запись уже существует, филиал
            закрыт, мест нет или есть пересечение времени.
        UnprocessableError: Если тема или филиал слота не подходят.

    Notes:
        Одна отметка пропуска допускает только одну запись (`UNIQUE`);
        отработка не списывает абонемент. В outbox пишется `makeup.booked`.

    Examples:
        >>> response = await create_makeup_booking(session, actor, payload)
    """
    attendance, missed_lesson, missed_group = await get_missed_attendance_context(
        session,
        actor,
        payload.attendance_id,
    )
    ensure_missed_attendance_status(attendance)
    existing_stmt: Any = select(MakeupBooking.id).where(MakeupBooking.missed_attendance_id == attendance.id).limit(1)
    existing_result: Any = await session.execute(existing_stmt)

    if existing_result.scalar_one_or_none() is not None:
        raise ConflictError("Отработка по этому пропуску уже создана.", code="makeup_already_exists")

    target_lesson, target_group, target_branch, target_course = await load_makeup_target(
        session,
        payload.target_lesson_id,
    )
    validate_makeup_topic_and_time(missed_lesson, target_lesson)
    await validate_makeup_slot_conditions(
        session,
        attendance,
        missed_group,
        target_lesson,
        target_group,
        target_branch,
        target_course,
    )
    booking: MakeupBooking = MakeupBooking(
        missed_attendance_id=attendance.id,
        target_lesson_id=target_lesson.id,
        student_id=attendance.student_id,
        status=MAKEUP_BOOKED_STATUS,
    )
    session.add(booking)
    await session.flush()
    await add_outbox_event(
        session,
        event_type=MAKEUP_BOOKED_EVENT_TYPE,
        payload={
            "makeup_id": str(booking.id),
            "missed_attendance_id": str(attendance.id),
            "target_lesson_id": str(target_lesson.id),
            "group_id": str(missed_group.id),
            "student_id": str(attendance.student_id),
        },
    )
    await session.commit()
    record_makeup_result(MAKEUP_BOOKED_STATUS)
    log_audit(
        AuditEvent.MAKEUP_BOOKED,
        actor_id=actor.id,
        branch_id=missed_group.branch_id,
        entity_type="makeup",
        entity_id=booking.id,
        details={
            "student_id": str(attendance.student_id),
            "missed_attendance_id": str(attendance.id),
            "target_lesson_id": str(target_lesson.id),
        },
    )
    await session.refresh(booking)

    return (await build_makeup_responses(session, [booking]))[0]


async def cancel_makeup_booking(
    session: AsyncSession,
    actor: User,
    booking_id: UUID,
) -> MakeupResponse:
    """
    Отменяет запись на отработку не позднее `MAKEUP_CANCEL_HOURS` до занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, родитель или завуч группы пропуска.
        booking_id: UUID записи на отработку.

    Returns:
        MakeupResponse: Отменённая запись.

    Raises:
        NotFoundError: Если запись не найдена или недоступна пользователю.
        ConflictError: Если запись не в статусе `booked` или отмена слишком поздно.

    Notes:
        Ставит статус `cancelled` и `cancelled_at`; пишет `makeup.cancelled`
        в outbox. Уникальность пропуска сохраняется, повторная запись по этому
        пропуску не создаётся.

    Examples:
        >>> response = await cancel_makeup_booking(session, actor, booking_id)
    """
    booking: MakeupBooking = await get_makeup_booking_or_404(session, booking_id)
    attendance: Attendance = await get_attendance_or_404(session, booking.missed_attendance_id)
    missed_lesson: Lesson = await get_lesson_or_404(session, attendance.lesson_id)
    missed_group: Group = await get_group_or_404(session, missed_lesson.group_id)
    await authorize_makeup_student_actor(session, actor, booking.student_id, missed_group)

    if booking.status != MAKEUP_BOOKED_STATUS:
        raise ConflictError("Отменить можно только активную запись на отработку.", code="makeup_not_booked")

    target_lesson: Lesson = await get_lesson_or_404(session, booking.target_lesson_id)

    if is_makeup_cancel_late(target_lesson.starts_at):
        raise ConflictError(
            "Отменить отработку уже нельзя: до занятия осталось меньше допустимого срока.",
            code="makeup_cancel_too_late",
        )

    booking.status = MAKEUP_CANCELLED_STATUS
    booking.cancelled_at = datetime.now(UTC)
    await add_outbox_event(
        session,
        event_type=MAKEUP_CANCELLED_EVENT_TYPE,
        payload={
            "makeup_id": str(booking.id),
            "missed_attendance_id": str(booking.missed_attendance_id),
            "target_lesson_id": str(booking.target_lesson_id),
            "group_id": str(missed_group.id),
            "student_id": str(booking.student_id),
        },
    )
    await session.commit()
    record_makeup_result(MAKEUP_CANCELLED_STATUS)
    log_audit(
        AuditEvent.MAKEUP_CANCELLED,
        actor_id=actor.id,
        branch_id=missed_group.branch_id,
        entity_type="makeup",
        entity_id=booking.id,
        details={"student_id": str(booking.student_id), "target_lesson_id": str(booking.target_lesson_id)},
    )
    await session.refresh(booking)

    return (await build_makeup_responses(session, [booking]))[0]


async def list_makeups_for_academic_head(session: AsyncSession, actor: User) -> list[MakeupBooking]:
    """
    Возвращает очередь отработок для завуча его групп.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Завуч.

    Returns:
        list[MakeupBooking]: Записи по группам пропуска или целевого занятия,
        где актор является завучем.

    Notes:
        Используется очередью отработок завуча.

    Examples:
        >>> bookings = await list_makeups_for_academic_head(session, actor)
    """
    missed_attendance = aliased(Attendance)
    missed_lesson = aliased(Lesson)
    target_lesson = aliased(Lesson)
    missed_group = aliased(Group)
    target_group = aliased(Group)
    statement: Any = (
        select(MakeupBooking)
        .join(missed_attendance, missed_attendance.id == MakeupBooking.missed_attendance_id)
        .join(missed_lesson, missed_lesson.id == missed_attendance.lesson_id)
        .join(missed_group, missed_group.id == missed_lesson.group_id)
        .join(target_lesson, target_lesson.id == MakeupBooking.target_lesson_id)
        .join(target_group, target_group.id == target_lesson.group_id)
        .where(or_(missed_group.academic_head_id == actor.id, target_group.academic_head_id == actor.id))
        .distinct()
        .order_by(MakeupBooking.created_at.desc())
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_makeups_for_branches(session: AsyncSession, actor: User) -> list[MakeupBooking]:
    """
    Возвращает очередь отработок в видимых филиалах для админа/директора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.

    Returns:
        list[MakeupBooking]: Записи целевых занятий филиалов из области видимости.

    Notes:
        Область филиалов определяется `resolve_visible_branches`.

    Examples:
        >>> bookings = await list_makeups_for_branches(session, actor)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.visible:
        return []

    statement: Any = (
        select(MakeupBooking)
        .join(Lesson, Lesson.id == MakeupBooking.target_lesson_id)
        .join(Group, Group.id == Lesson.group_id)
        .where(Group.branch_id.in_(scope.visible))
        .order_by(MakeupBooking.created_at.desc())
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_makeups(session: AsyncSession, actor: User) -> list[MakeupResponse]:
    """
    Возвращает записи на отработку согласно роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Returns:
        list[MakeupResponse]: Записи в порядке убывания даты создания.

    Raises:
        ForbiddenError: Если роль не может просматривать отработки.

    Notes:
        Завуч видит очередь своих групп, админ/директор — видимые филиалы,
        студент — свои записи, родитель — записи подопечных.

    Examples:
        >>> bookings = await list_makeups(session, actor)
    """
    bookings: list[MakeupBooking]

    if actor.role == UserRole.STUDENT.value:
        statement: Any = (
            select(MakeupBooking).where(MakeupBooking.student_id == actor.id).order_by(MakeupBooking.created_at.desc())
        )
        result: Any = await session.execute(statement)
        bookings = list(result.scalars().all())
    elif actor.role == UserRole.PARENT.value:
        ward_ids: set[UUID] = await get_active_ward_ids(session, actor.id)
        bookings = []

        if ward_ids:
            ward_stmt: Any = (
                select(MakeupBooking)
                .where(MakeupBooking.student_id.in_(ward_ids))
                .order_by(MakeupBooking.created_at.desc())
            )
            ward_result: Any = await session.execute(ward_stmt)
            bookings = list(ward_result.scalars().all())
    elif actor.role == UserRole.ACADEMIC_HEAD.value:
        bookings = await list_makeups_for_academic_head(session, actor)
    elif actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        bookings = await list_makeups_for_branches(session, actor)
    else:
        raise ForbiddenError()

    return await build_makeup_responses(session, bookings)


__all__ = [
    "build_makeup_responses",
    "cancel_makeup_booking",
    "create_makeup_booking",
    "list_makeups",
    "list_makeups_for_academic_head",
    "list_makeups_for_branches",
    "load_makeup_references",
]
