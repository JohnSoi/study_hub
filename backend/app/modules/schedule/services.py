"""
Сервисы модуля schedule: занятия, переносы, отмены, онлайн-ссылки, календарь и iCal.
"""

import secrets
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    API_V1_PREFIX,
    ConflictError,
    ForbiddenError,
    LessonFormat,
    NotFoundError,
    UnprocessableError,
    UserRole,
    hash_token,
    settings,
    validate_url,
)
from app.modules.catalog import (
    Course,
    CourseDelivery,
    CoursePlanItem,
    get_course_or_404,
    get_course_plan_items,
)
from app.modules.groups import (
    Group,
    GroupScheduleSlot,
    GroupStatus,
    GroupStudent,
    GroupStudentStatus,
    GroupTeacher,
    GuardianLink,
    GuardianLinkStatus,
    get_active_group_teachers,
    get_group_or_404,
    get_group_schedule_slots,
    get_manageable_group,
    get_visible_group,
    group_teacher_is_active,
)
from app.modules.identity import CalendarFeedToken, User, get_user_by_id
from app.modules.notifications import add_outbox_event, has_outbox_event
from app.modules.organization import (
    Branch,
    VisibleBranches,
    ensure_branch_open,
    get_branch_by_id,
    resolve_visible_branches,
)

from .consts import (
    ACTIVE_LESSON_STATUSES,
    CALENDAR_BRANCH_ROLES,
    CALENDAR_DEFAULT_TIMEZONE,
    CALENDAR_FEED_TOKEN_BYTES,
    LESSON_CANCELLED_BY_SCHOOL_STATUS,
    LESSON_CANCELLED_EVENT_TYPE,
    LESSON_CHANGE_DECISION_ROLES,
    LESSON_HELD_STATUS,
    LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
    LESSON_MEETING_LINK_PUBLISHED_EVENT_TYPE,
    LESSON_PLANNED_STATUS,
    LESSON_RESCHEDULED_EVENT_TYPE,
)
from .models import Lesson, LessonChangeRequest, LessonReschedule
from .schemas import (
    CalendarEventResponse,
    CalendarFeedTokenResponse,
    LessonCancelRequest,
    LessonChangeDecisionRequest,
    LessonChangeRequestCreate,
    LessonChangeRequestResponse,
    LessonGenerateRequest,
    LessonMeetingLinkRequest,
    LessonRescheduleRequest,
    LessonRescheduleResponse,
    LessonResponse,
    LessonUpdateRequest,
)
from .types import LessonChangeRequestStatus, LessonStatus
from .utils import (
    build_ical_feed,
    calendar_feed_bounds,
    ensure_future_moment,
    iter_schedule_moments,
    normalize_utc,
    parse_calendar_range,
    resolve_replacement_duration,
    resolve_replacement_format,
    resolve_replacement_location,
    resolve_replacement_meeting_url,
    validate_timezone_name,
)


async def group_has_held_lessons(session: AsyncSession, group_id: UUID) -> bool:
    """
    Проверяет наличие проведённых занятий у группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        bool: `True`, если у группы есть занятие в статусе `held`.

    Notes:
        Используется для запрета отмены активной группы с проведёнными занятиями.

    Examples:
        >>> has_held = await group_has_held_lessons(session, group_id)
    """
    statement: Any = select(Lesson.id).where(Lesson.group_id == group_id, Lesson.status == LESSON_HELD_STATUS).limit(1)
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def get_lesson_or_404(session: AsyncSession, lesson_id: UUID) -> Lesson:
    """
    Возвращает занятие по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_id: UUID занятия.

    Returns:
        Lesson: Найденное занятие.

    Raises:
        NotFoundError: Если занятие не существует.

    Notes:
        Используется всеми сервисами работы с занятиями.

    Examples:
        >>> lesson = await get_lesson_or_404(session, lesson_id)
    """
    statement: Any = select(Lesson).where(Lesson.id == lesson_id)
    result: Any = await session.execute(statement)
    lesson: Lesson | None = result.scalar_one_or_none()

    if lesson is None:
        raise NotFoundError()

    return lesson


async def list_group_lessons_raw(session: AsyncSession, group_id: UUID) -> list[Lesson]:
    """
    Возвращает все занятия группы в хронологическом порядке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        list[Lesson]: Занятия группы, упорядоченные по началу.

    Notes:
        Включает отменённые и проведённые занятия для журнала и календаря.

    Examples:
        >>> lessons = await list_group_lessons_raw(session, group_id)
    """
    statement: Any = select(Lesson).where(Lesson.group_id == group_id).order_by(Lesson.starts_at, Lesson.created_at)
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_primary_teacher_id(session: AsyncSession, group_id: UUID) -> UUID | None:
    """
    Возвращает UUID преподавателя для новых занятий группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        UUID | None: UUID основного активного преподавателя или первого активного.

    Notes:
        Если у группы нет активных преподавателей, возвращается `None`.

    Examples:
        >>> teacher_id = await get_primary_teacher_id(session, group_id)
    """
    teachers: list[GroupTeacher] = await get_active_group_teachers(session, group_id)

    if not teachers:
        return None

    for teacher in teachers:
        if teacher.is_primary:
            return teacher.teacher_id

    return teachers[0].teacher_id


async def student_is_active_in_group(session: AsyncSession, group_id: UUID, student_id: UUID) -> bool:
    """
    Проверяет активное зачисление студента в группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        student_id: UUID студента.

    Returns:
        bool: `True`, если есть активная запись студента в группе.

    Notes:
        Используется для доступа студентов к занятиям и создания запросов.

    Examples:
        >>> active = await student_is_active_in_group(session, group_id, student_id)
    """
    statement: Any = (
        select(GroupStudent.id)
        .where(
            GroupStudent.group_id == group_id,
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def guardian_has_active_student_in_group(session: AsyncSession, group_id: UUID, guardian_id: UUID) -> bool:
    """
    Проверяет наличие подопечного с активной связью в группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        guardian_id: UUID родителя или куратора.

    Returns:
        bool: `True`, если у родителя есть активный подопечный в группе.

    Notes:
        Учитываются только подтверждённые связи `active` и активные зачисления.

    Examples:
        >>> visible = await guardian_has_active_student_in_group(session, group_id, guardian_id)
    """
    statement: Any = (
        select(GroupStudent.id)
        .join(GuardianLink, GuardianLink.student_id == GroupStudent.student_id)
        .where(
            GroupStudent.group_id == group_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            GuardianLink.guardian_id == guardian_id,
            GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def ensure_group_read_access(session: AsyncSession, actor: User, group: Group) -> None:
    """
    Проверяет право пользователя видеть занятия группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group: Проверяемая группа.

    Raises:
        NotFoundError: Если группа не видна пользователю.

    Notes:
        Сотрудники получают доступ по правилам модуля groups; студент — при
        активном зачислении; родитель — при активной связи с подопечным группы.

    Examples:
        >>> await ensure_group_read_access(session, actor, group)
    """

    if actor.role in {
        UserRole.ADMIN.value,
        UserRole.DIRECTOR.value,
        UserRole.MANAGER.value,
        UserRole.ACADEMIC_HEAD.value,
        UserRole.TEACHER.value,
    }:
        await get_visible_group(session, actor, group.id)
        return

    if actor.role == UserRole.STUDENT.value:
        if await student_is_active_in_group(session, group.id, actor.id):
            return

        raise NotFoundError()

    if actor.role == UserRole.PARENT.value:
        if await guardian_has_active_student_in_group(session, group.id, actor.id):
            return

        raise NotFoundError()

    raise NotFoundError()


async def ensure_group_manage_access(session: AsyncSession, actor: User, group: Group) -> Group:
    """
    Проверяет право управления группой и её занятиями.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник.
        group: Проверяемая группа.

    Returns:
        Group: Группа с доступом управления.

    Raises:
        NotFoundError: Если группа не видима пользователю.
        ForbiddenError: Если роль или уровень доступа не позволяют управлять.

    Notes:
        Делегирует проверку публичному сервису `get_manageable_group`.

    Examples:
        >>> managed = await ensure_group_manage_access(session, actor, group)
    """

    return await get_manageable_group(session, actor, group.id)


async def ensure_group_teaching_access(session: AsyncSession, actor: User, group: Group) -> None:
    """
    Проверяет право преподавателя или завуча работать с занятиями группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group: Проверяемая группа.

    Raises:
        NotFoundError: Если группа не видима или преподаватель не назначен.
        ForbiddenError: Если роль не может изменять занятия.

    Notes:
        Управляющие роли (админ, директор, завуч) проходят проверку управления;
        преподаватель — только при активном назначении на группу.

    Examples:
        >>> await ensure_group_teaching_access(session, actor, group)
    """
    role_values: frozenset[str] = frozenset(role.value for role in LESSON_CHANGE_DECISION_ROLES)

    if actor.role in role_values:
        await get_manageable_group(session, actor, group.id)
        return

    if actor.role == UserRole.TEACHER.value:
        if not await group_teacher_is_active(session, group.id, actor.id):
            raise NotFoundError()

        return

    raise ForbiddenError()


async def get_visible_lesson(session: AsyncSession, actor: User, lesson_id: UUID) -> tuple[Lesson, Group]:
    """
    Возвращает занятие и его группу с проверкой видимости для пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        lesson_id: UUID занятия.

    Returns:
        tuple[Lesson, Group]: Занятие и его группа.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.

    Notes:
        Используется эндпоинтами чтения и изменения занятий.

    Examples:
        >>> lesson, group = await get_visible_lesson(session, actor, lesson_id)
    """
    lesson: Lesson = await get_lesson_or_404(session, lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)
    await ensure_group_read_access(session, actor, group)

    return lesson, group


async def generate_group_lessons(session: AsyncSession, group: Group) -> list[Lesson]:
    """
    Генерирует занятия по шаблону расписания на весь план курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа, для которой создаётся расписание.

    Returns:
        list[Lesson]: Созданные занятия (ещё не зафиксированные коммитом).

    Raises:
        ConflictError: Если у курса нет плана или у группы нет слотов расписания.
        NotFoundError: Если филиал группы не найден.

    Notes:
        Каждой теме плана в порядке `position` соответствует одно занятие;
        время вычисляется в часовом поясе филиала с учётом перехода на летнее
        время и сохраняется в UTC.

    Examples:
        >>> lessons = await generate_group_lessons(session, group)
    """
    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, group.course_id)

    if not plan_items:
        raise ConflictError("Для запуска группы нужен план курса.", code="group_plan_required")

    slots: list[GroupScheduleSlot] = await get_group_schedule_slots(session, group.id)

    if not slots:
        raise ConflictError("Для генерации занятий нужен шаблон расписания.", code="group_schedule_required")

    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    teacher_id: UUID | None = await get_primary_teacher_id(session, group.id)
    moments = iter_schedule_moments(group.start_date, slots, len(plan_items), branch.timezone)
    lessons: list[Lesson] = []

    for plan_item, moment in zip(plan_items, moments, strict=True):
        slot: GroupScheduleSlot = moment[0]
        lesson: Lesson = Lesson(
            group_id=group.id,
            plan_item_id=plan_item.id,
            teacher_id=teacher_id,
            starts_at=moment[1],
            ends_at=moment[2],
            status=LESSON_PLANNED_STATUS,
            format=slot.format,
            location=slot.location,
            meeting_url=slot.meeting_url,
        )
        lessons.append(lesson)

    session.add_all(lessons)
    await session.flush()

    return lessons


async def ensure_group_lessons_generated(session: AsyncSession, group: Group) -> list[Lesson]:
    """
    Генерирует занятия группы при активации, если они ещё не созданы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Активируемая группа.

    Returns:
        list[Lesson]: Существующие или новые занятия группы.

    Raises:
        ConflictError: Если нет плана курса или шаблона расписания.

    Notes:
        Вызывается из перехода группы `recruiting → active` до коммита
        транзакции, чтобы занятия создались атомарно со сменой статуса.

    Examples:
        >>> lessons = await ensure_group_lessons_generated(session, group)
    """
    existing: list[Lesson] = await list_group_lessons_raw(session, group.id)

    if existing:
        return existing

    return await generate_group_lessons(session, group)


async def validate_lesson_teacher(session: AsyncSession, teacher_id: UUID, branch_id: UUID) -> User:
    """
    Проверяет, что пользователь является активным преподавателем филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        branch_id: UUID филиала группы.

    Returns:
        User: Проверенный преподаватель.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не преподаватель, неактивен
            или не имеет доступа к филиалу.

    Notes:
        Используется при назначении преподавателя на конкретное занятие.

    Examples:
        >>> teacher = await validate_lesson_teacher(session, teacher_id, branch_id)
    """
    teacher: User | None = await get_user_by_id(session, teacher_id)

    if teacher is None:
        raise NotFoundError()

    if teacher.role != UserRole.TEACHER.value:
        raise UnprocessableError("Назначать можно только преподавателя.", code="user_not_teacher")

    if not teacher.is_active:
        raise UnprocessableError("Преподаватель неактивен.", code="user_inactive")

    scope: VisibleBranches = await resolve_visible_branches(session, teacher)

    if branch_id not in scope.visible:
        raise UnprocessableError(
            "Преподаватель не имеет доступа к филиалу группы.",
            code="teacher_branch_access_required",
        )

    return teacher


async def ensure_no_lesson_conflicts(
    session: AsyncSession,
    group_id: UUID,
    teacher_id: UUID | None,
    starts_at: datetime,
    ends_at: datetime,
    exclude_lesson_id: UUID | None,
) -> None:
    """
    Проверяет отсутствие пересечений нового времени занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        teacher_id: UUID преподавателя или `None`.
        starts_at: Новое начало занятия (UTC).
        ends_at: Новое окончание занятия (UTC).
        exclude_lesson_id: UUID переносимого занятия, исключаемый из проверки.

    Raises:
        ConflictError: При пересечении с занятием преподавателя
            (`teacher_schedule_conflict`) или группы (`group_schedule_conflict`).

    Notes:
        Учитываются только запланированные и проведённые занятия.

    Examples:
        >>> await ensure_no_lesson_conflicts(session, group_id, teacher_id, start, end, lesson_id)
    """

    if teacher_id is not None:
        teacher_stmt: Any = select(Lesson.id).where(
            Lesson.teacher_id == teacher_id,
            Lesson.status.in_(ACTIVE_LESSON_STATUSES),
            Lesson.starts_at < ends_at,
            Lesson.ends_at > starts_at,
        )

        if exclude_lesson_id is not None:
            teacher_stmt = teacher_stmt.where(Lesson.id != exclude_lesson_id)

        teacher_result: Any = await session.execute(teacher_stmt.limit(1))

        if teacher_result.scalar_one_or_none() is not None:
            raise ConflictError("У преподавателя уже есть занятие в это время.", code="teacher_schedule_conflict")

    group_stmt: Any = select(Lesson.id).where(
        Lesson.group_id == group_id,
        Lesson.status.in_(ACTIVE_LESSON_STATUSES),
        Lesson.starts_at < ends_at,
        Lesson.ends_at > starts_at,
    )

    if exclude_lesson_id is not None:
        group_stmt = group_stmt.where(Lesson.id != exclude_lesson_id)

    group_result: Any = await session.execute(group_stmt.limit(1))

    if group_result.scalar_one_or_none() is not None:
        raise ConflictError("У группы уже есть занятие в это время.", code="group_schedule_conflict")


def find_plan_item(plan_items: list[CoursePlanItem], plan_item_id: UUID) -> CoursePlanItem:
    """
    Находит тему плана по UUID или выбрасывает `404`.

    Args:
        plan_items: Темы плана курса в порядке позиций.
        plan_item_id: UUID искомой темы.

    Returns:
        CoursePlanItem: Найденная тема плана.

    Raises:
        NotFoundError: Если тема не принадлежит плану курса.

    Notes:
        Используется при создании отдельного занятия для темы.

    Examples:
        >>> item = find_plan_item(plan_items, plan_item_id)
    """

    for item in plan_items:
        if item.id == plan_item_id:
            return item

    raise NotFoundError()


async def create_replacement_lesson(
    session: AsyncSession,
    group: Group,
    payload: LessonGenerateRequest,
) -> Lesson:
    """
    Создаёт одно новое занятие для темы плана (например, после отмены школы).

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Активная группа.
        payload: Параметры нового занятия.

    Returns:
        Lesson: Созданное запланированное занятие.

    Raises:
        UnprocessableError: Если не заданы тема/время, время в прошлом
            или некорректен URL.
        NotFoundError: Если тема плана или филиал не найдены.
        ConflictError: Если филиал закрыт или время пересекается с занятиями.

    Notes:
        Тема привязывается к переданному `plan_item_id`, порядок плана не
        нарушается; ссылка может быть взята из шаблона расписания.

    Examples:
        >>> lesson = await create_replacement_lesson(session, group, payload)
    """

    if payload.plan_item_id is None or payload.starts_at is None:
        raise UnprocessableError(
            "Для создания отдельного занятия нужны тема плана и время начала.",
            code="lesson_fields_required",
        )

    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, group.course_id)
    plan_item: CoursePlanItem = find_plan_item(plan_items, payload.plan_item_id)
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)
    starts_at: datetime = ensure_future_moment(payload.starts_at)
    course: Course = await get_course_or_404(session, group.course_id)
    duration: int = resolve_replacement_duration(payload.duration_minutes, course.lesson_duration_minutes)
    ends_at: datetime = starts_at + timedelta(minutes=duration)
    teacher_id: UUID | None = await get_primary_teacher_id(session, group.id)
    await ensure_no_lesson_conflicts(session, group.id, teacher_id, starts_at, ends_at, None)
    slots: list[GroupScheduleSlot] = await get_group_schedule_slots(session, group.id)
    first_slot: GroupScheduleSlot | None = slots[0] if slots else None
    format_value: str = resolve_replacement_format(
        payload.format,
        first_slot,
        course.delivery == CourseDelivery.ONLINE.value,
    )
    meeting_url: str | None = resolve_replacement_meeting_url(payload.meeting_url, first_slot)
    location: str | None = resolve_replacement_location(payload.location, first_slot)
    lesson: Lesson = Lesson(
        group_id=group.id,
        plan_item_id=plan_item.id,
        teacher_id=teacher_id,
        starts_at=starts_at,
        ends_at=ends_at,
        status=LESSON_PLANNED_STATUS,
        format=format_value,
        location=location,
        meeting_url=meeting_url,
    )
    session.add(lesson)
    await session.flush()

    return lesson


async def build_lesson_responses(session: AsyncSession, lessons: list[Lesson]) -> list[LessonResponse]:
    """
    Собирает DTO занятий с темами плана и признаком переноса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lessons: Список ORM-моделей занятий.

    Returns:
        list[LessonResponse]: Представления занятий в переданном порядке.

    Notes:
        Темы плана и история переносов загружаются пакетно без запросов в цикле.

    Examples:
        >>> responses = await build_lesson_responses(session, lessons)
    """

    if not lessons:
        return []

    plan_item_ids: set[UUID] = {lesson.plan_item_id for lesson in lessons}
    plan_stmt: Any = select(CoursePlanItem).where(CoursePlanItem.id.in_(plan_item_ids))
    plan_result: Any = await session.execute(plan_stmt)
    plan_map: dict[UUID, CoursePlanItem] = {item.id: item for item in plan_result.scalars().all()}
    lesson_ids: list[UUID] = [lesson.id for lesson in lessons]
    reschedule_stmt: Any = (
        select(LessonReschedule.lesson_id).where(LessonReschedule.lesson_id.in_(lesson_ids)).distinct()
    )
    reschedule_result: Any = await session.execute(reschedule_stmt)
    rescheduled_ids: set[UUID] = set(reschedule_result.scalars().all())
    responses: list[LessonResponse] = []

    for lesson in lessons:
        plan_item: CoursePlanItem = plan_map[lesson.plan_item_id]
        responses.append(build_lesson_response(lesson, plan_item, lesson.id in rescheduled_ids))

    return responses


def build_lesson_response(lesson: Lesson, plan_item: CoursePlanItem, is_rescheduled: bool) -> LessonResponse:
    """
    Собирает DTO одного занятия.

    Args:
        lesson: ORM-модель занятия.
        plan_item: Тема учебного плана занятия.
        is_rescheduled: Признак наличия истории переносов.

    Returns:
        LessonResponse: Представление занятия.

    Notes:
        Используется сервисами занятий и списками.

    Examples:
        >>> response = build_lesson_response(lesson, plan_item, False)
    """

    return LessonResponse(
        id=lesson.id,
        group_id=lesson.group_id,
        plan_item_id=lesson.plan_item_id,
        plan_item_title=plan_item.title,
        plan_item_position=plan_item.position,
        teacher_id=lesson.teacher_id,
        starts_at=lesson.starts_at,
        ends_at=lesson.ends_at,
        status=LessonStatus(lesson.status),
        format=lesson.format,
        location=lesson.location,
        meeting_url=lesson.meeting_url,
        meeting_link_published_at=lesson.meeting_link_published_at,
        cancellation_reason=lesson.cancellation_reason,
        is_rescheduled=is_rescheduled,
        created_at=lesson.created_at,
        updated_at=lesson.updated_at,
    )


async def build_single_lesson_response(session: AsyncSession, lesson: Lesson) -> LessonResponse:
    """
    Собирает DTO одного занятия с загрузкой темы и истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson: ORM-модель занятия.

    Returns:
        LessonResponse: Представление занятия.

    Notes:
        Удобная обёртка для ответов изменяющих эндпоинтов.

    Examples:
        >>> response = await build_single_lesson_response(session, lesson)
    """
    responses: list[LessonResponse] = await build_lesson_responses(session, [lesson])

    return responses[0]


async def generate_group_lessons_action(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    payload: LessonGenerateRequest,
) -> list[LessonResponse]:
    """
    Генерирует расписание группы или создаёт одно новое занятие.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управления группой.
        group_id: UUID группы.
        payload: Параметры генерации или нового занятия.

    Returns:
        list[LessonResponse]: Созданные занятия.

    Raises:
        ConflictError: Если группа не активна, занятия уже созданы или
            время нового занятия конфликтует.
        NotFoundError: Если группа не видна или не найдена.
        UnprocessableError: Если параметры нового занятия некорректны.

    Notes:
        Без полей темы и времени выполняется генерация на весь план курса
        (только для активной группы без занятий).

    Examples:
        >>> response = await generate_group_lessons_action(session, actor, group_id, payload)
    """
    group: Group = await get_manageable_group(session, actor, group_id)

    if group.status != GroupStatus.ACTIVE.value:
        raise ConflictError("Занятия можно создавать только у активной группы.", code="group_not_active")

    if payload.plan_item_id is not None or payload.starts_at is not None:
        lesson: Lesson = await create_replacement_lesson(session, group, payload)
        await session.commit()
        await session.refresh(lesson)
        return await build_lesson_responses(session, [lesson])

    existing: list[Lesson] = await list_group_lessons_raw(session, group.id)

    if existing:
        raise ConflictError("Занятия группы уже сгенерированы.", code="lessons_already_generated")

    lessons: list[Lesson] = await generate_group_lessons(session, group)
    await session.commit()

    return await build_lesson_responses(session, lessons)


async def list_group_lessons(session: AsyncSession, actor: User, group_id: UUID) -> list[LessonResponse]:
    """
    Возвращает занятия группы, доступные пользователю.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group_id: UUID группы.

    Returns:
        list[LessonResponse]: Занятия группы в хронологическом порядке.

    Raises:
        NotFoundError: Если группа не найдена или не видна пользователю.

    Notes:
        Доступ имеют сотрудники по правилам групп, студенты группы и их родители.

    Examples:
        >>> lessons = await list_group_lessons(session, actor, group_id)
    """
    group: Group = await get_group_or_404(session, group_id)
    await ensure_group_read_access(session, actor, group)
    lessons: list[Lesson] = await list_group_lessons_raw(session, group.id)

    return await build_lesson_responses(session, lessons)


async def update_lesson(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonUpdateRequest,
) -> LessonResponse:
    """
    Частично обновляет параметры запланированного занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Завуч, директор, админ или преподаватель группы.
        lesson_id: UUID занятия.
        payload: Изменяемые поля занятия.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на изменение занятия.
        ConflictError: Если занятие уже не запланировано.
        UnprocessableError: Если новый преподаватель не подходит.

    Notes:
        Время меняется переносом, ссылка — публикацией онлайн-ссылки.

    Examples:
        >>> response = await update_lesson(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Изменять можно только запланированное занятие.", code="lesson_not_planned")

    fields_set: set[str] = set(payload.model_fields_set)

    if "format" in fields_set and payload.format is not None:
        lesson.format = payload.format.value

    if "location" in fields_set:
        lesson.location = payload.location

    if "teacher_id" in fields_set and payload.teacher_id is not None:
        await validate_lesson_teacher(session, payload.teacher_id, group.branch_id)
        lesson.teacher_id = payload.teacher_id

    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def validate_reschedule_target(
    session: AsyncSession,
    lesson: Lesson,
    group: Group,
    new_starts_at: datetime,
) -> tuple[datetime, datetime]:
    """
    Проверяет новое время переноса занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson: Переносимое занятие.
        group: Группа занятия.
        new_starts_at: Желаемое время начала.

    Returns:
        tuple[datetime, datetime]: Проверенные начало и окончание в UTC.

    Raises:
        UnprocessableError: Если время в прошлом.
        NotFoundError: Если филиал не найден.
        ConflictError: Если филиал закрыт или есть пересечение занятий.

    Notes:
        Длительность занятия сохраняется, остальные занятия группы не меняются.

    Examples:
        >>> start, end = await validate_reschedule_target(session, lesson, group, new_start)
    """
    starts_at: datetime = ensure_future_moment(new_starts_at)
    duration: timedelta = normalize_utc(lesson.ends_at) - normalize_utc(lesson.starts_at)
    ends_at: datetime = starts_at + duration
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)
    await ensure_no_lesson_conflicts(session, group.id, lesson.teacher_id, starts_at, ends_at, lesson.id)

    return starts_at, ends_at


async def apply_lesson_reschedule(
    session: AsyncSession,
    lesson: Lesson,
    group: Group,
    starts_at: datetime,
    ends_at: datetime,
    actor: User,
    reason: str | None,
) -> LessonReschedule:
    """
    Применяет перенос занятия и записывает историю с событием уведомления.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson: Переносимое занятие.
        group: Группа занятия.
        starts_at: Новое начало занятия (UTC).
        ends_at: Новое окончание занятия (UTC).
        actor: Инициатор переноса.
        reason: Причина переноса.

    Returns:
        LessonReschedule: Созданная запись истории переноса.

    Notes:
        Выполняет `flush`, но не `commit`; событие `lesson.rescheduled`
        пишется в outbox той же транзакции.

    Examples:
        >>> history = await apply_lesson_reschedule(session, lesson, group, start, end, actor, "Причина")
    """
    old_starts_at: datetime = normalize_utc(lesson.starts_at)
    old_ends_at: datetime = normalize_utc(lesson.ends_at)
    cleaned_reason: str | None = reason.strip() if reason else None
    history: LessonReschedule = LessonReschedule(
        lesson_id=lesson.id,
        old_starts_at=old_starts_at,
        old_ends_at=old_ends_at,
        new_starts_at=starts_at,
        new_ends_at=ends_at,
        initiated_by=actor.id,
        initiated_by_role=actor.role,
        reason=cleaned_reason,
    )
    lesson.starts_at = starts_at
    lesson.ends_at = ends_at
    session.add(history)
    await add_outbox_event(
        session,
        event_type=LESSON_RESCHEDULED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "starts_at": starts_at.isoformat(),
            "ends_at": ends_at.isoformat(),
        },
    )
    await session.flush()

    return history


async def reschedule_lesson(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonRescheduleRequest,
) -> LessonResponse:
    """
    Переносит одно занятие с проверкой конфликтов и сохранением истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Завуч, директор, админ или преподаватель группы.
        lesson_id: UUID занятия.
        payload: Новое время и причина переноса.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на перенос.
        ConflictError: Если занятие не запланировано, филиал закрыт или
            новое время пересекается с занятиями.
        UnprocessableError: Если новое время в прошлом.

    Notes:
        Остальные занятия группы не сдвигаются; абонемент и оплата не меняются.

    Examples:
        >>> response = await reschedule_lesson(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Перенести можно только запланированное занятие.", code="lesson_not_planned")

    starts_at, ends_at = await validate_reschedule_target(session, lesson, group, payload.new_starts_at)
    await apply_lesson_reschedule(session, lesson, group, starts_at, ends_at, actor, payload.reason)
    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def list_lesson_reschedules(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
) -> list[LessonRescheduleResponse]:
    """
    Возвращает историю переносов занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        lesson_id: UUID занятия.

    Returns:
        list[LessonRescheduleResponse]: Записи истории в порядке создания.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.

    Notes:
        Используется журналом переносов и отображением актуального времени.

    Examples:
        >>> history = await list_lesson_reschedules(session, actor, lesson_id)
    """
    lesson, _group = await get_visible_lesson(session, actor, lesson_id)
    statement: Any = (
        select(LessonReschedule).where(LessonReschedule.lesson_id == lesson.id).order_by(LessonReschedule.created_at)
    )
    result: Any = await session.execute(statement)
    rows: list[LessonReschedule] = list(result.scalars().all())

    return [LessonRescheduleResponse.model_validate(row) for row in rows]


async def cancel_lesson_by_school(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonCancelRequest,
) -> LessonResponse:
    """
    Отменяет занятие школой без сдвига тем плана.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управления группой.
        lesson_id: UUID занятия.
        payload: Причина отмены.

    Returns:
        LessonResponse: Отменённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если причина пустая.

    Notes:
        Тема остаётся непройденной и переходит на новое занятие, создаваемое
        завучем; в outbox пишется событие `lesson.cancelled`.

    Examples:
        >>> response = await cancel_lesson_by_school(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_manage_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Отменить можно только запланированное занятие.", code="lesson_not_planned")

    reason: str = payload.reason.strip()

    if not reason:
        raise UnprocessableError("Причина отмены не может быть пустой.", code="invalid_cancellation_reason")

    lesson.status = LESSON_CANCELLED_BY_SCHOOL_STATUS
    lesson.cancellation_reason = reason
    await add_outbox_event(
        session,
        event_type=LESSON_CANCELLED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "reason": reason,
        },
    )
    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def resolve_current_plan_item_id(session: AsyncSession, group: Group) -> UUID | None:
    """
    Определяет тему плана, которую группа должна провести следующей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа.

    Returns:
        UUID | None: UUID первой непроведённой темы или `None`, если все темы проведены.

    Notes:
        Строгий порядок тем проверяется по позициям `course_plan_items`
        и наличию хотя бы одного занятия со статусом `held` для темы.

    Examples:
        >>> current_id = await resolve_current_plan_item_id(session, group)
    """
    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, group.course_id)
    held_stmt: Any = (
        select(Lesson.plan_item_id).where(Lesson.group_id == group.id, Lesson.status == LESSON_HELD_STATUS).distinct()
    )
    held_result: Any = await session.execute(held_stmt)
    held_ids: set[UUID] = set(held_result.scalars().all())

    for plan_item in plan_items:
        if plan_item.id not in held_ids:
            return plan_item.id

    return None


async def mark_lesson_held(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
) -> LessonResponse:
    """
    Отмечает занятие как проведённое с проверкой строгого порядка тем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        lesson_id: UUID занятия.

    Returns:
        LessonResponse: Проведённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на проведение.
        ConflictError: Если занятие не запланировано или нарушает порядок тем
            (`plan_order_violation`).

    Notes:
        Провести можно только занятие текущей темы группы; после этого
        открывается следующая тема плана.

    Examples:
        >>> response = await mark_lesson_held(session, actor, lesson_id)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Провести можно только запланированное занятие.", code="lesson_not_planned")

    current_plan_item_id: UUID | None = await resolve_current_plan_item_id(session, group)

    if current_plan_item_id != lesson.plan_item_id:
        raise ConflictError(
            "Нельзя провести занятие не по текущей теме плана.",
            code="plan_order_violation",
        )

    lesson.status = LESSON_HELD_STATUS
    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def publish_lesson_meeting_link(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonMeetingLinkRequest,
) -> LessonResponse:
    """
    Публикует или изменяет онлайн-ссылку занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        lesson_id: UUID занятия.
        payload: URL видеоконференции.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на изменение занятия.
        ConflictError: Если занятие не запланировано.
        InvalidUrlError: Если URL не прошёл валидацию.

    Notes:
        Фиксирует `meeting_link_published_at` и пишет событие
        `lesson.meeting_link_published` в outbox для уведомления студентов.

    Examples:
        >>> response = await publish_lesson_meeting_link(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Публиковать ссылку можно только для запланированного занятия.", code="lesson_not_planned")

    validated_url: str = validate_url(payload.meeting_url)
    lesson.meeting_url = validated_url
    lesson.meeting_link_published_at = datetime.now(UTC)
    await add_outbox_event(
        session,
        event_type=LESSON_MEETING_LINK_PUBLISHED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
        },
    )
    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def process_missing_meeting_links(session: AsyncSession) -> int:
    """
    Создаёт уведомления о пропущенных онлайн-ссылках перед началом занятий.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        int: Количество созданных outbox-событий.

    Raises:
        OSError: Не выбрасывается явно; ошибки БД пробрасываются вызывающим кодом.

    Notes:
        Проверяет запланированные онлайн-занятия без ссылки, до старта которых
        осталось не больше `meeting_link_lead_minutes` минут курса. Повторное
        событие по тому же занятию не создаётся.

    Examples:
        >>> count = await process_missing_meeting_links(session)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(Lesson, Group, Course)
        .join(Group, Group.id == Lesson.group_id)
        .join(Course, Course.id == Group.course_id)
        .where(
            Lesson.format == LessonFormat.ONLINE.value,
            Lesson.status == LESSON_PLANNED_STATUS,
            or_(Lesson.meeting_url.is_(None), Lesson.meeting_url == ""),
            Lesson.starts_at > now,
        )
    )
    result: Any = await session.execute(statement)
    created_count: int = 0

    for row in result.all():
        lesson: Lesson = row[0]
        group: Group = row[1]
        course: Course = row[2]
        lead_minutes: int = course.meeting_link_lead_minutes
        deadline: datetime = normalize_utc(lesson.starts_at) - timedelta(minutes=lead_minutes)

        if now < deadline:
            continue

        exists: bool = await has_outbox_event(
            session,
            event_type=LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
            payload_key="lesson_id",
            payload_value=str(lesson.id),
        )

        if exists:
            continue

        await add_outbox_event(
            session,
            event_type=LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
            payload={
                "lesson_id": str(lesson.id),
                "group_id": str(group.id),
                "teacher_id": str(lesson.teacher_id) if lesson.teacher_id is not None else None,
                "academic_head_id": str(group.academic_head_id) if group.academic_head_id is not None else None,
                "starts_at": normalize_utc(lesson.starts_at).isoformat(),
            },
        )
        created_count += 1

    if created_count:
        await session.commit()

    return created_count


async def get_change_request_or_404(session: AsyncSession, request_id: UUID) -> LessonChangeRequest:
    """
    Возвращает запрос на перенос по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        request_id: UUID запроса.

    Returns:
        LessonChangeRequest: Найденный запрос.

    Raises:
        NotFoundError: Если запрос не существует.

    Notes:
        Используется сервисом решения запроса.

    Examples:
        >>> request = await get_change_request_or_404(session, request_id)
    """
    statement: Any = select(LessonChangeRequest).where(LessonChangeRequest.id == request_id)
    result: Any = await session.execute(statement)
    request: LessonChangeRequest | None = result.scalar_one_or_none()

    if request is None:
        raise NotFoundError()

    return request


async def create_lesson_change_request(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonChangeRequestCreate,
) -> LessonChangeRequestResponse:
    """
    Создаёт запрос студента группы на перенос занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, активно зачисленный в группу занятия.
        lesson_id: UUID занятия.
        payload: Желаемое время и причина.

    Returns:
        LessonChangeRequestResponse: Созданный запрос в статусе `pending`.

    Raises:
        ForbiddenError: Если пользователь не студент.
        NotFoundError: Если занятие не найдено или студент не зачислен в группу.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если желаемое время в прошлом.

    Notes:
        Запрос не меняет расписание до решения завуча группы.

    Examples:
        >>> response = await create_lesson_change_request(session, actor, lesson_id, payload)
    """
    lesson: Lesson = await get_lesson_or_404(session, lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)

    if not await student_is_active_in_group(session, group.id, actor.id):
        raise NotFoundError()

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Запросить перенос можно только для запланированного занятия.", code="lesson_not_planned")

    requested: datetime | None = None

    if payload.requested_starts_at is not None:
        requested = ensure_future_moment(payload.requested_starts_at, code="requested_time_in_past")

    reason: str | None = payload.reason.strip() if payload.reason else None
    request: LessonChangeRequest = LessonChangeRequest(
        lesson_id=lesson.id,
        student_id=actor.id,
        requested_starts_at=requested,
        reason=reason,
        status=LessonChangeRequestStatus.PENDING.value,
    )
    session.add(request)
    await session.commit()
    await session.refresh(request)

    return LessonChangeRequestResponse.model_validate(request)


async def decide_lesson_change_request(
    session: AsyncSession,
    actor: User,
    request_id: UUID,
    payload: LessonChangeDecisionRequest,
) -> LessonChangeRequestResponse:
    """
    Принимает решение завуча по запросу студента на перенос.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Управляющий сотрудник (админ, директор, завуч группы).
        request_id: UUID запроса.
        payload: Решение и комментарий.

    Returns:
        LessonChangeRequestResponse: Запрос с заполненным решением.

    Raises:
        NotFoundError: Если запрос или группа не видимы.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если запрос уже решён или занятие не запланировано.
        UnprocessableError: Если статус решения недопустим или не указано время.

    Notes:
        При одобрении занятие переносится на запрошенное студентом время
        с проверкой конфликтов и записью истории.

    Examples:
        >>> response = await decide_lesson_change_request(session, actor, request_id, payload)
    """
    request: LessonChangeRequest = await get_change_request_or_404(session, request_id)
    lesson: Lesson = await get_lesson_or_404(session, request.lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)
    await ensure_group_manage_access(session, actor, group)

    if request.status != LessonChangeRequestStatus.PENDING.value:
        raise ConflictError("Запрос уже рассмотрен.", code="change_request_decided")

    if payload.status not in {LessonChangeRequestStatus.APPROVED, LessonChangeRequestStatus.REJECTED}:
        raise UnprocessableError("Решение должно быть approved или rejected.", code="invalid_decision_status")

    if payload.status == LessonChangeRequestStatus.APPROVED:
        if request.requested_starts_at is None:
            raise UnprocessableError("Не указано желаемое время переноса.", code="requested_time_required")

        if lesson.status != LESSON_PLANNED_STATUS:
            raise ConflictError("Перенести можно только запланированное занятие.", code="lesson_not_planned")

        starts_at, ends_at = await validate_reschedule_target(
            session,
            lesson,
            group,
            request.requested_starts_at,
        )
        await apply_lesson_reschedule(
            session,
            lesson,
            group,
            starts_at,
            ends_at,
            actor,
            request.reason or payload.decision_comment,
        )

    request.status = payload.status.value
    request.decided_by = actor.id
    request.decided_at = datetime.now(UTC)
    request.decision_comment = payload.decision_comment
    await session.commit()
    await session.refresh(request)

    return LessonChangeRequestResponse.model_validate(request)


async def fetch_admin_calendar_lessons(
    session: AsyncSession,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия всех филиалов за период для администратора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия, пересекающие период, по возрастанию начала.

    Notes:
        Используется администратором с флагом `has_all_branches`.

    Examples:
        >>> lessons = await fetch_admin_calendar_lessons(session, start, end)
    """
    statement: Any = select(Lesson).where(Lesson.starts_at < to_dt, Lesson.ends_at > from_dt).order_by(Lesson.starts_at)
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def fetch_branch_calendar_lessons(
    session: AsyncSession,
    branch_ids: frozenset[UUID],
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия выбранных филиалов за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_ids: Множество UUID доступных филиалов.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия филиалов в хронологическом порядке.

    Notes:
        Пустое множество филиалов возвращает пустой список без запроса.

    Examples:
        >>> lessons = await fetch_branch_calendar_lessons(session, branch_ids, start, end)
    """

    if not branch_ids:
        return []

    statement: Any = (
        select(Lesson)
        .join(Group, Group.id == Lesson.group_id)
        .where(
            Group.branch_id.in_(branch_ids),
            Lesson.starts_at < to_dt,
            Lesson.ends_at > from_dt,
        )
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def fetch_academic_head_calendar_lessons(
    session: AsyncSession,
    academic_head_id: UUID,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия групп, за которые отвечает завуч.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        academic_head_id: UUID завуча.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия групп завуча в хронологическом порядке.

    Notes:
        Используется календарём и iCal-подпиской завуча.

    Examples:
        >>> lessons = await fetch_academic_head_calendar_lessons(session, head_id, start, end)
    """
    statement: Any = (
        select(Lesson)
        .join(Group, Group.id == Lesson.group_id)
        .where(
            Group.academic_head_id == academic_head_id,
            Lesson.starts_at < to_dt,
            Lesson.ends_at > from_dt,
        )
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def fetch_teacher_calendar_lessons(
    session: AsyncSession,
    teacher_id: UUID,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия преподавателя за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия преподавателя в хронологическом порядке.

    Notes:
        Отбираются занятия с `lessons.teacher_id`, равным UUID пользователя.

    Examples:
        >>> lessons = await fetch_teacher_calendar_lessons(session, teacher_id, start, end)
    """
    statement: Any = (
        select(Lesson)
        .where(
            Lesson.teacher_id == teacher_id,
            Lesson.starts_at < to_dt,
            Lesson.ends_at > from_dt,
        )
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def fetch_student_calendar_lessons(
    session: AsyncSession,
    student_id: UUID,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия активных групп студента за период.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия студента в хронологическом порядке.

    Notes:
        Учитываются только записи `group_students` со статусом `active`.

    Examples:
        >>> lessons = await fetch_student_calendar_lessons(session, student_id, start, end)
    """
    statement: Any = (
        select(Lesson)
        .join(GroupStudent, GroupStudent.group_id == Lesson.group_id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            Lesson.starts_at < to_dt,
            Lesson.ends_at > from_dt,
        )
        .distinct()
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def fetch_parent_calendar_lessons(
    session: AsyncSession,
    guardian_id: UUID,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия активных групп подопечных родителя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        guardian_id: UUID родителя или куратора.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Занятия подопечных в хронологическом порядке.

    Notes:
        Учитываются только подтверждённые активные связи `guardian_links`.

    Examples:
        >>> lessons = await fetch_parent_calendar_lessons(session, guardian_id, start, end)
    """
    statement: Any = (
        select(Lesson)
        .join(GroupStudent, GroupStudent.group_id == Lesson.group_id)
        .join(GuardianLink, GuardianLink.student_id == GroupStudent.student_id)
        .where(
            GuardianLink.guardian_id == guardian_id,
            GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            Lesson.starts_at < to_dt,
            Lesson.ends_at > from_dt,
        )
        .distinct()
        .order_by(Lesson.starts_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_calendar_lessons(
    session: AsyncSession,
    actor: User,
    from_dt: datetime,
    to_dt: datetime,
) -> list[Lesson]:
    """
    Возвращает занятия, доступные пользователю в календаре по его роли.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        from_dt: Начало периода в UTC.
        to_dt: Окончание периода в UTC.

    Returns:
        list[Lesson]: Доступные занятия в хронологическом порядке.

    Raises:
        ValueError: Не выбрасывается явно; ошибки БД пробрасываются.

    Notes:
        Админ с `has_all_branches` видит все занятия; остальные сотрудники —
        по доступным филиалам; завуч — свои группы; преподаватель — свои
        занятия; студент — свои группы; родитель — группы подопечных.

    Examples:
        >>> lessons = await list_calendar_lessons(session, actor, start, end)
    """
    branch_role_values: frozenset[str] = frozenset(role.value for role in CALENDAR_BRANCH_ROLES)

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return await fetch_admin_calendar_lessons(session, from_dt, to_dt)

    if actor.role in branch_role_values:
        scope: VisibleBranches = await resolve_visible_branches(session, actor)

        return await fetch_branch_calendar_lessons(session, scope.visible, from_dt, to_dt)

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        return await fetch_academic_head_calendar_lessons(session, actor.id, from_dt, to_dt)

    if actor.role == UserRole.TEACHER.value:
        return await fetch_teacher_calendar_lessons(session, actor.id, from_dt, to_dt)

    if actor.role == UserRole.STUDENT.value:
        return await fetch_student_calendar_lessons(session, actor.id, from_dt, to_dt)

    if actor.role == UserRole.PARENT.value:
        return await fetch_parent_calendar_lessons(session, actor.id, from_dt, to_dt)

    return []


def build_calendar_event(
    lesson: Lesson,
    group: Group,
    course: Course,
    branch: Branch,
    plan_item: CoursePlanItem,
    is_rescheduled: bool,
    zone: ZoneInfo,
    timezone_name: str,
) -> CalendarEventResponse:
    """
    Собирает элемент календаря из ORM-моделей.

    Args:
        lesson: Занятие.
        group: Группа занятия.
        course: Курс группы.
        branch: Филиал группы.
        plan_item: Тема плана занятия.
        is_rescheduled: Признак наличия переносов.
        zone: Часовой пояс выдачи.
        timezone_name: Имя часового пояса выдачи.

    Returns:
        CalendarEventResponse: Элемент календаря.

    Notes:
        Время переводится из UTC в запрошенный часовой пояс.

    Examples:
        >>> item = build_calendar_event(lesson, group, course, branch, plan_item, False, zone, "UTC")
    """
    starts_local: datetime = normalize_utc(lesson.starts_at).astimezone(zone)
    ends_local: datetime = normalize_utc(lesson.ends_at).astimezone(zone)

    return CalendarEventResponse(
        id=lesson.id,
        group_id=group.id,
        group_title=group.title,
        course_id=course.id,
        course_title=course.title,
        plan_item_id=lesson.plan_item_id,
        topic_title=plan_item.title,
        branch_id=branch.id,
        branch_name=branch.name,
        starts_at=starts_local,
        ends_at=ends_local,
        timezone=timezone_name,
        format=lesson.format,
        location=lesson.location,
        meeting_url=lesson.meeting_url,
        status=LessonStatus(lesson.status),
        is_rescheduled=is_rescheduled,
        cancellation_reason=lesson.cancellation_reason,
    )


async def load_calendar_references(
    session: AsyncSession,
    lessons: list[Lesson],
) -> tuple[
    dict[UUID, Group],
    dict[UUID, Course],
    dict[UUID, Branch],
    dict[UUID, CoursePlanItem],
    set[UUID],
]:
    """
    Пакетно загружает связанные сущности для элементов календаря.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lessons: Непустой список занятий.

    Returns:
        tuple: Словари групп, курсов, филиалов, тем плана и множество UUID
        перенесённых занятий.

    Raises:
        ValueError: Не выбрасывается явно; ошибки БД пробрасываются.

    Notes:
        Предотвращает N+1 запросы при сборке календаря и iCal-ленты.

    Examples:
        >>> maps = await load_calendar_references(session, lessons)
    """
    group_ids: set[UUID] = {lesson.group_id for lesson in lessons}
    group_result: Any = await session.execute(select(Group).where(Group.id.in_(group_ids)))
    group_map: dict[UUID, Group] = {group.id: group for group in group_result.scalars().all()}
    course_ids: set[UUID] = {group.course_id for group in group_map.values()}
    course_result: Any = await session.execute(select(Course).where(Course.id.in_(course_ids)))
    course_map: dict[UUID, Course] = {course.id: course for course in course_result.scalars().all()}
    branch_ids: set[UUID] = {group.branch_id for group in group_map.values()}
    branch_result: Any = await session.execute(select(Branch).where(Branch.id.in_(branch_ids)))
    branch_map: dict[UUID, Branch] = {branch.id: branch for branch in branch_result.scalars().all()}
    plan_item_ids: set[UUID] = {lesson.plan_item_id for lesson in lessons}
    plan_result: Any = await session.execute(select(CoursePlanItem).where(CoursePlanItem.id.in_(plan_item_ids)))
    plan_map: dict[UUID, CoursePlanItem] = {item.id: item for item in plan_result.scalars().all()}
    lesson_ids: list[UUID] = [lesson.id for lesson in lessons]
    reschedule_result: Any = await session.execute(
        select(LessonReschedule.lesson_id).where(LessonReschedule.lesson_id.in_(lesson_ids)).distinct()
    )
    rescheduled_ids: set[UUID] = set(reschedule_result.scalars().all())

    return group_map, course_map, branch_map, plan_map, rescheduled_ids


async def build_calendar_events(
    session: AsyncSession,
    lessons: list[Lesson],
    timezone_name: str,
) -> list[CalendarEventResponse]:
    """
    Собирает элементы календаря для списка занятий.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lessons: Занятия, доступные пользователю.
        timezone_name: Часовой пояс выдачи IANA.

    Returns:
        list[CalendarEventResponse]: Элементы календаря в переданном порядке.

    Raises:
        UnprocessableError: Если часовой пояс некорректен.

    Notes:
        Связанные группы, курсы, филиалы, темы и история переносов
        загружаются пакетно.

    Examples:
        >>> events = await build_calendar_events(session, lessons, "Europe/Moscow")
    """

    if not lessons:
        return []

    zone_name: str = validate_timezone_name(timezone_name)
    zone: ZoneInfo = ZoneInfo(zone_name)
    group_map, course_map, branch_map, plan_map, rescheduled_ids = await load_calendar_references(session, lessons)
    events: list[CalendarEventResponse] = []

    for lesson in lessons:
        group: Group = group_map[lesson.group_id]
        events.append(
            build_calendar_event(
                lesson,
                group,
                course_map[group.course_id],
                branch_map[group.branch_id],
                plan_map[lesson.plan_item_id],
                lesson.id in rescheduled_ids,
                zone,
                zone_name,
            )
        )

    return events


async def get_calendar(
    session: AsyncSession,
    actor: User,
    from_date: date,
    to_date: date,
    timezone_name: str,
) -> list[CalendarEventResponse]:
    """
    Возвращает календарь пользователя за диапазон локальных дат.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        from_date: Начальная дата диапазона.
        to_date: Конечная дата диапазона.
        timezone_name: Часовой пояс выдачи и интерпретации дат.

    Returns:
        list[CalendarEventResponse]: Элементы календаря пользователя.

    Raises:
        UnprocessableError: Если даты или часовой пояс некорректны.

    Notes:
        Выдача ограничена ролью пользователя согласно §8.6 спецификации.

    Examples:
        >>> events = await get_calendar(session, actor, date(2027, 1, 1), date(2027, 1, 31), "UTC")
    """
    start_dt, end_dt = parse_calendar_range(from_date, to_date, timezone_name)
    lessons: list[Lesson] = await list_calendar_lessons(session, actor, start_dt, end_dt)

    return await build_calendar_events(session, lessons, timezone_name)


async def issue_calendar_feed_token(
    session: AsyncSession,
    actor: User,
) -> CalendarFeedTokenResponse:
    """
    Выдаёт новый персональный токен iCal-подписки и отзывает прежние.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Returns:
        CalendarFeedTokenResponse: Открытый токен, URL ленты и срок действия.

    Raises:
        ValueError: Не выбрасывается явно; ошибки БД пробрасываются.

    Notes:
        В БД сохраняется только SHA-256-хэш токена; открытый токен
        показывается один раз. Прежние активные токены пользователя отзываются.

    Examples:
        >>> issued = await issue_calendar_feed_token(session, actor)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = select(CalendarFeedToken).where(
        CalendarFeedToken.user_id == actor.id,
        CalendarFeedToken.revoked_at.is_(None),
    )
    result: Any = await session.execute(statement)

    for existing in result.scalars().all():
        existing.revoked_at = now

    plain_token: str = secrets.token_urlsafe(CALENDAR_FEED_TOKEN_BYTES)
    expires_at: datetime = now + timedelta(days=settings.calendar_token_ttl_days)
    record: CalendarFeedToken = CalendarFeedToken(
        user_id=actor.id,
        token_hash=hash_token(plain_token),
        expires_at=expires_at,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    feed_url: str = f"{settings.base_url.rstrip('/')}{API_V1_PREFIX}/calendar/feed/{plain_token}.ics"

    return CalendarFeedTokenResponse(
        token=plain_token,
        feed_url=feed_url,
        expires_at=record.expires_at,
        created_at=record.created_at,
    )


async def revoke_calendar_feed_tokens(session: AsyncSession, actor: User) -> None:
    """
    Отзывает все активные токены iCal-подписки пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Notes:
        После отзыва ссылки лент перестают работать.

    Examples:
        >>> await revoke_calendar_feed_tokens(session, actor)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = select(CalendarFeedToken).where(
        CalendarFeedToken.user_id == actor.id,
        CalendarFeedToken.revoked_at.is_(None),
    )
    result: Any = await session.execute(statement)

    for existing in result.scalars().all():
        existing.revoked_at = now

    await session.commit()


async def resolve_calendar_feed_user(session: AsyncSession, token: str) -> User:
    """
    Находит активного пользователя по токену iCal-ленты.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        token: Открытый токен из URL ленты.

    Returns:
        User: Владелец действующего токена.

    Raises:
        NotFoundError: Если токен неизвестен, отозван, истёк или пользователь неактивен.

    Notes:
        Токен ищется по SHA-256-хэшу; ответы не раскрывают причину отказа.

    Examples:
        >>> user = await resolve_calendar_feed_user(session, token)
    """
    token_hash: str = hash_token(token)
    statement: Any = select(CalendarFeedToken).where(CalendarFeedToken.token_hash == token_hash)
    result: Any = await session.execute(statement)
    record: CalendarFeedToken | None = result.scalar_one_or_none()

    if record is None or record.revoked_at is not None:
        raise NotFoundError()

    if record.expires_at is not None and normalize_utc(record.expires_at) <= datetime.now(UTC):
        raise NotFoundError()

    user: User | None = await get_user_by_id(session, record.user_id)

    if user is None or not user.is_active:
        raise NotFoundError()

    return user


async def build_calendar_feed(session: AsyncSession, token: str) -> bytes:
    """
    Формирует iCalendar-ленту по персональному токену.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        token: Открытый токен из URL ленты.

    Returns:
        bytes: Содержимое `.ics` с данными пользователя согласно его роли.

    Raises:
        NotFoundError: Если токен недействителен или пользователь неактивен.

    Notes:
        Использует те же правила видимости, что и `GET /calendar`.

    Examples:
        >>> payload = await build_calendar_feed(session, token)
        >>> payload.startswith(b"BEGIN:VCALENDAR")
        True
    """
    user: User = await resolve_calendar_feed_user(session, token)
    start_dt, end_dt = calendar_feed_bounds()
    lessons: list[Lesson] = await list_calendar_lessons(session, user, start_dt, end_dt)
    events: list[CalendarEventResponse] = await build_calendar_events(session, lessons, CALENDAR_DEFAULT_TIMEZONE)

    return build_ical_feed(events, f"StudyHub — {user.role}")


__all__ = [
    "apply_lesson_reschedule",
    "build_calendar_event",
    "build_calendar_events",
    "build_calendar_feed",
    "build_lesson_response",
    "build_lesson_responses",
    "build_single_lesson_response",
    "cancel_lesson_by_school",
    "create_lesson_change_request",
    "create_replacement_lesson",
    "decide_lesson_change_request",
    "ensure_group_lessons_generated",
    "ensure_group_manage_access",
    "ensure_group_read_access",
    "ensure_group_teaching_access",
    "ensure_no_lesson_conflicts",
    "fetch_academic_head_calendar_lessons",
    "fetch_admin_calendar_lessons",
    "fetch_branch_calendar_lessons",
    "fetch_parent_calendar_lessons",
    "fetch_student_calendar_lessons",
    "fetch_teacher_calendar_lessons",
    "generate_group_lessons",
    "generate_group_lessons_action",
    "get_calendar",
    "get_change_request_or_404",
    "get_lesson_or_404",
    "get_primary_teacher_id",
    "get_visible_lesson",
    "group_has_held_lessons",
    "guardian_has_active_student_in_group",
    "issue_calendar_feed_token",
    "list_calendar_lessons",
    "list_group_lessons",
    "list_group_lessons_raw",
    "list_lesson_reschedules",
    "load_calendar_references",
    "mark_lesson_held",
    "find_plan_item",
    "process_missing_meeting_links",
    "publish_lesson_meeting_link",
    "resolve_calendar_feed_user",
    "resolve_current_plan_item_id",
    "reschedule_lesson",
    "revoke_calendar_feed_tokens",
    "student_is_active_in_group",
    "update_lesson",
    "validate_lesson_teacher",
    "validate_reschedule_target",
]
