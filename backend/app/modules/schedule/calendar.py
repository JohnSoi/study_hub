"""
Сервисы календаря и iCal-подписки модуля schedule.
"""

import secrets
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    API_V1_PREFIX,
    NotFoundError,
    UserRole,
    hash_token,
    settings,
)
from app.modules.catalog import (
    Course,
    CoursePlanItem,
)
from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    GuardianLink,
    GuardianLinkStatus,
)
from app.modules.identity import CalendarFeedToken, User, get_user_by_id
from app.modules.organization import (
    Branch,
    VisibleBranches,
    resolve_visible_branches,
)

from .consts import (
    CALENDAR_BRANCH_ROLES,
    CALENDAR_DEFAULT_TIMEZONE,
    CALENDAR_FEED_TOKEN_BYTES,
)
from .models import Lesson, LessonReschedule
from .schemas import (
    CalendarEventResponse,
    CalendarFeedTokenResponse,
)
from .types import LessonStatus
from .utils import (
    build_ical_feed,
    calendar_feed_bounds,
    normalize_utc,
    parse_calendar_range,
    validate_timezone_name,
)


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
    "build_calendar_event",
    "build_calendar_events",
    "build_calendar_feed",
    "fetch_academic_head_calendar_lessons",
    "fetch_admin_calendar_lessons",
    "fetch_branch_calendar_lessons",
    "fetch_parent_calendar_lessons",
    "fetch_student_calendar_lessons",
    "fetch_teacher_calendar_lessons",
    "get_calendar",
    "issue_calendar_feed_token",
    "list_calendar_lessons",
    "load_calendar_references",
    "resolve_calendar_feed_user",
    "revoke_calendar_feed_tokens",
]
