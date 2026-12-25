"""
Сервисы генерации, изменения и выдачи занятий модуля schedule.
"""

from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    NotFoundError,
    UnprocessableError,
    UserRole,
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
    get_group_or_404,
    get_group_schedule_slots,
    get_manageable_group,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    VisibleBranches,
    ensure_branch_open,
    get_branch_by_id,
    resolve_visible_branches,
)

from .access import (
    ensure_group_read_access,
    ensure_group_teaching_access,
    get_primary_teacher_id,
    get_visible_lesson,
    list_group_lessons_raw,
)
from .consts import (
    ACTIVE_LESSON_STATUSES,
    LESSON_PLANNED_STATUS,
)
from .models import Lesson, LessonReschedule
from .schemas import (
    LessonGenerateRequest,
    LessonResponse,
    LessonUpdateRequest,
)
from .types import LessonStatus
from .utils import (
    ensure_future_moment,
    iter_schedule_moments,
    resolve_replacement_duration,
    resolve_replacement_format,
    resolve_replacement_location,
    resolve_replacement_meeting_url,
)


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


__all__ = [
    "build_lesson_response",
    "build_lesson_responses",
    "build_single_lesson_response",
    "create_replacement_lesson",
    "ensure_group_lessons_generated",
    "ensure_no_lesson_conflicts",
    "find_plan_item",
    "generate_group_lessons",
    "generate_group_lessons_action",
    "list_group_lessons",
    "update_lesson",
    "validate_lesson_teacher",
]
