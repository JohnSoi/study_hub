"""
Сервисы проверки и подбора слотов отработок.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
)
from app.modules.catalog import (
    Course,
    CourseDelivery,
    CoursePlanItem,
    get_plan_item_or_404,
)
from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    get_group_or_404,
)
from app.modules.identity import User
from app.modules.organization import (
    Branch,
    ensure_branch_open,
    is_branch_closed,
)
from app.modules.schedule import (
    Lesson,
    LessonStatus,
    ensure_group_manage_access,
    get_lesson_or_404,
)

from .attendance_services import (
    get_attendance_or_404,
    is_active_guardian,
)
from .consts import (
    MAKEUP_BOOKED_STATUS,
    MAKEUP_MISSED_ATTENDANCE_STATUSES,
)
from .models import Attendance, MakeupBooking
from .schemas import (
    MakeupAvailableSlotResponse,
)
from .utils import (
    intervals_overlap,
    normalize_utc,
)


async def get_makeup_booking_or_404(session: AsyncSession, booking_id: UUID) -> MakeupBooking:
    """
    Возвращает запись на отработку по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        booking_id: UUID записи на отработку.

    Returns:
        MakeupBooking: Найденная запись.

    Raises:
        NotFoundError: Если запись не существует.

    Notes:
        Используется отменой отработки.

    Examples:
        >>> booking = await get_makeup_booking_or_404(session, booking_id)
    """
    statement: Any = select(MakeupBooking).where(MakeupBooking.id == booking_id)
    result: Any = await session.execute(statement)
    booking: MakeupBooking | None = result.scalar_one_or_none()

    if booking is None:
        raise NotFoundError()

    return booking


async def authorize_makeup_student_actor(
    session: AsyncSession,
    actor: User,
    student_id: UUID,
    missed_group: Group,
) -> None:
    """
    Проверяет право пользователя действовать от имени студента по отработке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, родитель или завуч.
        student_id: UUID студента.
        missed_group: Группа пропущенного занятия.

    Raises:
        NotFoundError: Если студент/подопечный не принадлежит актору или
            завуч не управляет группой.
        ForbiddenError: Если роль не может создавать/отменять отработки.

    Notes:
        Студент действует только за себя, родитель — за подопечного с активной
        связью, завуч — от имени студента своей группы.

    Examples:
        >>> await authorize_makeup_student_actor(session, actor, student_id, missed_group)
    """

    if actor.role == UserRole.STUDENT.value:
        if actor.id != student_id:
            raise NotFoundError()

        return

    if actor.role == UserRole.PARENT.value:
        if not await is_active_guardian(session, actor.id, student_id):
            raise NotFoundError()

        return

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        await ensure_group_manage_access(session, actor, missed_group)
        return

    raise ForbiddenError()


async def get_missed_attendance_context(
    session: AsyncSession,
    actor: User,
    attendance_id: UUID,
) -> tuple[Attendance, Lesson, Group]:
    """
    Возвращает отметку пропуска, её занятие и группу с проверкой доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, родитель или завуч.
        attendance_id: UUID отметки пропущенного занятия.

    Returns:
        tuple[Attendance, Lesson, Group]: Отметка, пропущенное занятие и группа.

    Raises:
        NotFoundError: Если отметка не найдена или недоступна пользователю.
        ForbiddenError: Если роль не может работать с отработками.

    Notes:
        Проверка роли выполняется до сервисных проверок статуса пропуска.

    Examples:
        >>> attendance, lesson, group = await get_missed_attendance_context(session, actor, attendance_id)
    """
    attendance: Attendance = await get_attendance_or_404(session, attendance_id)
    lesson: Lesson = await get_lesson_or_404(session, attendance.lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)
    await authorize_makeup_student_actor(session, actor, attendance.student_id, group)

    return attendance, lesson, group


def ensure_missed_attendance_status(attendance: Attendance) -> None:
    """
    Проверяет, что отметка подходит для создания отработки.

    Args:
        attendance: Отметка пропущенного занятия.

    Raises:
        ConflictError: Если статус не `absent` и не `excused`.

    Notes:
        Отработка возможна только по неуважительному или уважительному пропуску.

    Examples:
        >>> ensure_missed_attendance_status(attendance)
    """

    if attendance.status not in MAKEUP_MISSED_ATTENDANCE_STATUSES:
        raise ConflictError(
            "Отработка доступна только для пропуска absent или excused.",
            code="attendance_not_missed",
        )


async def resolve_student_branch_id(session: AsyncSession, student_id: UUID, fallback_branch_id: UUID) -> UUID:
    """
    Определяет текущий филиал студента по активной группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        fallback_branch_id: Филиал пропущенного занятия при отсутствии активной группы.

    Returns:
        UUID: UUID филиала студента.

    Notes:
        Используется для проверки совпадения филиала слота отработки.

    Examples:
        >>> branch_id = await resolve_student_branch_id(session, student_id, fallback_branch_id)
    """
    statement: Any = (
        select(Group.branch_id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)
    branch_id: UUID | None = result.scalar_one_or_none()

    if branch_id is None:
        return fallback_branch_id

    return branch_id


async def load_group_active_counts(session: AsyncSession, group_ids: set[UUID]) -> dict[UUID, int]:
    """
    Считает активных студентов по группам.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_ids: UUID групп.

    Returns:
        dict[UUID, int]: Количество активных студентов по каждой группе.

    Notes:
        Пустое множество групп возвращает пустой словарь без запроса.

    Examples:
        >>> counts = await load_group_active_counts(session, group_ids)
    """

    if not group_ids:
        return {}

    statement: Any = (
        select(GroupStudent.group_id, func.count())
        .where(
            GroupStudent.group_id.in_(group_ids),
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .group_by(GroupStudent.group_id)
    )
    result: Any = await session.execute(statement)

    return {row[0]: int(row[1]) for row in result.all()}


async def load_lesson_makeup_counts(session: AsyncSession, lesson_ids: set[UUID]) -> dict[UUID, int]:
    """
    Считает активные записи на отработку по целевым занятиям.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_ids: UUID занятий.

    Returns:
        dict[UUID, int]: Количество записей в статусе `booked`.

    Notes:
        Учитываются только незавершённые активные отработки.

    Examples:
        >>> counts = await load_lesson_makeup_counts(session, lesson_ids)
    """

    if not lesson_ids:
        return {}

    statement: Any = (
        select(MakeupBooking.target_lesson_id, func.count())
        .where(
            MakeupBooking.target_lesson_id.in_(lesson_ids),
            MakeupBooking.status == MAKEUP_BOOKED_STATUS,
        )
        .group_by(MakeupBooking.target_lesson_id)
    )
    result: Any = await session.execute(statement)

    return {row[0]: int(row[1]) for row in result.all()}


async def load_student_busy_context(
    session: AsyncSession,
    student_id: UUID,
) -> tuple[list[tuple[UUID, datetime, datetime]], set[UUID]]:
    """
    Загружает занятость студента для проверки пересечений отработок.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        tuple: Интервалы занятий/отработок `(lesson_id, starts_at, ends_at)` и
        множество UUID занятий, на которые уже есть активная запись на отработку.

    Notes:
        Учитываются занятия активных групп студента (`planned`/`held`) и
        активные записи на отработку (`booked`).

    Examples:
        >>> intervals, booked_ids = await load_student_busy_context(session, student_id)
    """
    lesson_stmt: Any = (
        select(Lesson.id, Lesson.starts_at, Lesson.ends_at)
        .join(GroupStudent, GroupStudent.group_id == Lesson.group_id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            Lesson.status.in_((LessonStatus.PLANNED.value, LessonStatus.HELD.value)),
        )
    )
    lesson_result: Any = await session.execute(lesson_stmt)
    intervals: list[tuple[UUID, datetime, datetime]] = [
        (row[0], normalize_utc(row[1]), normalize_utc(row[2])) for row in lesson_result.all()
    ]
    makeup_stmt: Any = (
        select(Lesson.id, Lesson.starts_at, Lesson.ends_at)
        .join(MakeupBooking, MakeupBooking.target_lesson_id == Lesson.id)
        .where(
            MakeupBooking.student_id == student_id,
            MakeupBooking.status == MAKEUP_BOOKED_STATUS,
        )
    )
    makeup_result: Any = await session.execute(makeup_stmt)
    booked_target_ids: set[UUID] = set()

    for row in makeup_result.all():
        target_id: UUID = row[0]
        intervals.append((target_id, normalize_utc(row[1]), normalize_utc(row[2])))
        booked_target_ids.add(target_id)

    return intervals, booked_target_ids


def student_has_time_conflict(
    intervals: list[tuple[UUID, datetime, datetime]],
    target_lesson_id: UUID,
    target_start: datetime,
    target_end: datetime,
) -> bool:
    """
    Проверяет пересечение целевого занятия с занятостью студента.

    Args:
        intervals: Интервалы занятости студента.
        target_lesson_id: UUID проверяемого занятия.
        target_start: Начало проверяемого занятия (UTC).
        target_end: Окончание проверяемого занятия (UTC).

    Returns:
        bool: `True`, если есть другое занятие/отработка в это же время.

    Notes:
        Само проверяемое занятие исключается из проверки.

    Examples:
        >>> student_has_time_conflict(intervals, lesson_id, start, end)
        False
    """

    for busy_lesson_id, busy_start, busy_end in intervals:
        if busy_lesson_id == target_lesson_id:
            continue

        if intervals_overlap(busy_start, busy_end, target_start, target_end):
            return True

    return False


def is_target_branch_allowed(
    student_branch_id: UUID,
    target_branch: Branch,
    course: Course,
) -> bool:
    """
    Проверяет допустимость филиала слота для отработки.

    Args:
        student_branch_id: UUID текущего филиала студента.
        target_branch: Филиал целевого занятия.
        course: Курс целевого занятия.

    Returns:
        bool: `True`, если филиал совпадает с филиалом студента или курс
        онлайн-only и филиал целевого занятия онлайн.

    Notes:
        Отработка в другом офлайн-филиале не допускается.

    Examples:
        >>> is_target_branch_allowed(student_branch_id, target_branch, course)
        True
    """

    if target_branch.id == student_branch_id:
        return True

    return course.delivery == CourseDelivery.ONLINE.value and target_branch.is_online


def is_makeup_candidate_available(
    lesson: Lesson,
    group: Group,
    branch: Branch,
    course: Course,
    student_branch_id: UUID,
    active_count: int,
    makeup_count: int,
    intervals: list[tuple[UUID, datetime, datetime]],
    booked_target_ids: set[UUID],
) -> bool:
    """
    Проверяет доступность одного слота отработки.

    Args:
        lesson: Целевое занятие.
        group: Группа целевого занятия.
        branch: Филиал целевого занятия.
        course: Курс целевого занятия.
        student_branch_id: UUID филиала студента.
        active_count: Количество активных студентов группы.
        makeup_count: Количество активных записей на отработку.
        intervals: Интервалы занятости студента.
        booked_target_ids: Занятия, на которые уже есть активная запись студента.

    Returns:
        bool: `True`, если слот свободен, открыт, подходит по филиалу/времени/месту.

    Notes:
        Используется и списком слотов, и проверкой создания записи.

    Examples:
        >>> is_makeup_candidate_available(lesson, group, branch, course, ...)
        True
    """

    if is_branch_closed(branch):
        return False

    if not is_target_branch_allowed(student_branch_id, branch, course):
        return False

    if lesson.id in booked_target_ids:
        return False

    if active_count + makeup_count >= group.capacity:
        return False

    return not student_has_time_conflict(
        intervals, lesson.id, normalize_utc(lesson.starts_at), normalize_utc(lesson.ends_at)
    )


async def fetch_makeup_candidates(
    session: AsyncSession,
    plan_item_id: UUID,
    excluded_lesson_id: UUID,
) -> list[tuple[Lesson, Group, Branch, Course]]:
    """
    Возвращает будущие запланированные занятия той же темы плана.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        plan_item_id: UUID темы пропущенного занятия.
        excluded_lesson_id: UUID пропущенного занятия для исключения.

    Returns:
        list[tuple[Lesson, Group, Branch, Course]]: Кандидаты в порядке начала.

    Notes:
        Финальная фильтрация по филиалу, вместимости и пересечениям выполняется
        вызывающим сервисом.

    Examples:
        >>> candidates = await fetch_makeup_candidates(session, plan_item_id, missed_lesson_id)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(Lesson, Group, Branch, Course)
        .join(Group, Group.id == Lesson.group_id)
        .join(Branch, Branch.id == Group.branch_id)
        .join(Course, Course.id == Group.course_id)
        .where(
            Lesson.plan_item_id == plan_item_id,
            Lesson.status == LessonStatus.PLANNED.value,
            Lesson.starts_at > now,
            Lesson.id != excluded_lesson_id,
        )
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return [(row[0], row[1], row[2], row[3]) for row in result.all()]


async def list_makeup_available_slots(
    session: AsyncSession,
    actor: User,
    attendance_id: UUID,
) -> list[MakeupAvailableSlotResponse]:
    """
    Возвращает свободные слоты для отработки пропущенного занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, родитель или завуч.
        attendance_id: UUID отметки пропущенного занятия.

    Returns:
        list[MakeupAvailableSlotResponse]: Подходящие будущие занятия той же темы.

    Raises:
        NotFoundError: Если отметка не найдена или недоступна пользователю.
        ConflictError: Если отметка не является пропуском `absent`/`excused`.

    Notes:
        Слоты проверяются по теме плана, будущему времени, филиалу, открытости
        филиала, вместимости (активные студенты + отработки) и пересечениям.

    Examples:
        >>> slots = await list_makeup_available_slots(session, actor, attendance_id)
    """
    attendance, missed_lesson, missed_group = await get_missed_attendance_context(session, actor, attendance_id)
    ensure_missed_attendance_status(attendance)
    candidates = await fetch_makeup_candidates(session, missed_lesson.plan_item_id, missed_lesson.id)

    if not candidates:
        return []

    plan_item: CoursePlanItem = await get_plan_item_or_404(session, missed_lesson.plan_item_id)
    student_branch_id: UUID = await resolve_student_branch_id(session, attendance.student_id, missed_group.branch_id)
    group_ids: set[UUID] = {row[1].id for row in candidates}
    lesson_ids: set[UUID] = {row[0].id for row in candidates}
    active_counts: dict[UUID, int] = await load_group_active_counts(session, group_ids)
    makeup_counts: dict[UUID, int] = await load_lesson_makeup_counts(session, lesson_ids)
    intervals, booked_target_ids = await load_student_busy_context(session, attendance.student_id)
    slots: list[MakeupAvailableSlotResponse] = []

    for lesson, group, branch, course in candidates:
        active_count: int = active_counts.get(group.id, 0)
        makeup_count: int = makeup_counts.get(lesson.id, 0)

        if not is_makeup_candidate_available(
            lesson,
            group,
            branch,
            course,
            student_branch_id,
            active_count,
            makeup_count,
            intervals,
            booked_target_ids,
        ):
            continue

        free_places: int = group.capacity - active_count - makeup_count
        slots.append(
            MakeupAvailableSlotResponse(
                id=lesson.id,
                group_id=group.id,
                group_title=group.title,
                course_id=course.id,
                course_title=course.title,
                plan_item_id=lesson.plan_item_id,
                topic_title=plan_item.title,
                branch_id=branch.id,
                branch_name=branch.name,
                starts_at=lesson.starts_at,
                ends_at=lesson.ends_at,
                format=lesson.format,
                location=lesson.location,
                meeting_url=lesson.meeting_url,
                free_places=free_places,
            )
        )

    return slots


async def load_makeup_target(
    session: AsyncSession,
    target_lesson_id: UUID,
) -> tuple[Lesson, Group, Branch, Course]:
    """
    Загружает целевое занятие отработки со группой, филиалом и курсом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        target_lesson_id: UUID целевого занятия.

    Returns:
        tuple[Lesson, Group, Branch, Course]: Занятие и связанные сущности.

    Raises:
        NotFoundError: Если занятие не найдено.

    Notes:
        Используется созданием записи на отработку.

    Examples:
        >>> lesson, group, branch, course = await load_makeup_target(session, target_lesson_id)
    """
    statement: Any = (
        select(Lesson, Group, Branch, Course)
        .join(Group, Group.id == Lesson.group_id)
        .join(Branch, Branch.id == Group.branch_id)
        .join(Course, Course.id == Group.course_id)
        .where(Lesson.id == target_lesson_id)
    )
    result: Any = await session.execute(statement)
    row: Any | None = result.first()

    if row is None:
        raise NotFoundError()

    return row[0], row[1], row[2], row[3]


def validate_makeup_topic_and_time(missed_lesson: Lesson, target_lesson: Lesson) -> None:
    """
    Проверяет тему, статус и будущее время целевого занятия.

    Args:
        missed_lesson: Пропущенное занятие.
        target_lesson: Выбранное занятие для отработки.

    Raises:
        UnprocessableError: Если тема целевого занятия не совпадает с пропущенной
            (`makeup_topic_mismatch`).
        ConflictError: Если целевое занятие не запланировано или уже началось.

    Notes:
        Тема определяется по `plan_item_id`; отработка возможна только на
        будущем занятии в статусе `planned`.

    Examples:
        >>> validate_makeup_topic_and_time(missed_lesson, target_lesson)
    """

    if target_lesson.plan_item_id != missed_lesson.plan_item_id:
        raise UnprocessableError(
            "Слот отработки должен относиться к той же теме плана.",
            code="makeup_topic_mismatch",
        )

    if target_lesson.status != LessonStatus.PLANNED.value:
        raise ConflictError("Выбранное занятие недоступно для отработки.", code="makeup_slot_unavailable")

    if normalize_utc(target_lesson.starts_at) <= datetime.now(UTC):
        raise ConflictError("Нельзя записаться на прошедшее занятие.", code="makeup_slot_in_past")


async def validate_makeup_slot_conditions(
    session: AsyncSession,
    attendance: Attendance,
    missed_group: Group,
    target_lesson: Lesson,
    target_group: Group,
    target_branch: Branch,
    target_course: Course,
) -> None:
    """
    Проверяет филиал, вместимость и пересечения для создания отработки.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        attendance: Отметка пропущенного занятия.
        missed_group: Группа пропущенного занятия.
        target_lesson: Целевое занятие.
        target_group: Группа целевого занятия.
        target_branch: Филиал целевого занятия.
        target_course: Курс целевого занятия.

    Raises:
        ConflictError: Если филиал закрыт, мест нет или есть пересечение/запись.
        UnprocessableError: Если филиал не подходит студенту.

    Notes:
        Повторяет условия доступности слота из §9 спецификации.

    Examples:
        >>> await validate_makeup_slot_conditions(session, attendance, missed_group, ...)
    """
    ensure_branch_open(target_branch)
    student_branch_id: UUID = await resolve_student_branch_id(session, attendance.student_id, missed_group.branch_id)

    if not is_target_branch_allowed(student_branch_id, target_branch, target_course):
        raise UnprocessableError(
            "Слот отработки находится в недоступном филиале.",
            code="makeup_branch_mismatch",
        )

    active_count: int = (await load_group_active_counts(session, {target_group.id})).get(target_group.id, 0)
    makeup_count: int = (await load_lesson_makeup_counts(session, {target_lesson.id})).get(target_lesson.id, 0)

    if active_count + makeup_count >= target_group.capacity:
        raise ConflictError("В выбранном занятии нет свободных мест для отработки.", code="makeup_slot_full")

    intervals, booked_target_ids = await load_student_busy_context(session, attendance.student_id)

    if target_lesson.id in booked_target_ids:
        raise ConflictError("Студент уже записан на отработку в это занятие.", code="makeup_target_already_booked")

    if student_has_time_conflict(
        intervals,
        target_lesson.id,
        normalize_utc(target_lesson.starts_at),
        normalize_utc(target_lesson.ends_at),
    ):
        raise ConflictError("У студента уже есть занятие в это время.", code="makeup_time_conflict")


__all__ = [
    "authorize_makeup_student_actor",
    "ensure_missed_attendance_status",
    "fetch_makeup_candidates",
    "get_makeup_booking_or_404",
    "get_missed_attendance_context",
    "is_makeup_candidate_available",
    "is_target_branch_allowed",
    "list_makeup_available_slots",
    "load_group_active_counts",
    "load_lesson_makeup_counts",
    "load_makeup_target",
    "load_student_busy_context",
    "resolve_student_branch_id",
    "student_has_time_conflict",
    "validate_makeup_slot_conditions",
    "validate_makeup_topic_and_time",
]
