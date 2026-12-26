"""
Определение получателей доменных событий модуля notifications.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    GroupTeacher,
    GuardianLink,
    GuardianLinkStatus,
)

from .consts import (
    ATTENDANCE_PARENT_EVENT_TYPE,
    GROUP_EVENT_TYPES,
    STUDENT_PARENT_EVENT_TYPES,
)

FALLBACK_RECIPIENT_KEYS: tuple[str, ...] = (
    "student_id",
    "parent_id",
    "guardian_id",
    "teacher_id",
    "manager_id",
    "user_id",
    "academic_head_id",
    "recipient_id",
    "author_user_id",
)


def parse_uuid(value: Any) -> UUID | None:
    """
    Разбирает UUID из значения payload, игнорируя некорректные строки.

    Args:
        value: Значение поля payload.

    Returns:
        UUID | None: Разобранный UUID или `None`.

    Notes:
        Ошибки формата не приводят к исключениям воркера.

    Examples:
        >>> parse_uuid("550e8400-e29b-41d4-a716-446655440000") is not None
        True
    """

    if isinstance(value, UUID):
        return value

    if not isinstance(value, str) or not value:
        return None

    try:
        return UUID(value)
    except ValueError:
        return None


async def get_parent_user_ids(session: AsyncSession, student_ids: set[UUID]) -> set[UUID]:
    """
    Возвращает родителей с активной связью с указанными студентами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_ids: Множество UUID студентов.

    Returns:
        set[UUID]: UUID родителей/кураторов с активной связью.

    Notes:
        Неподтверждённые и отозванные связи не учитываются.

    Examples:
        >>> parent_ids = await get_parent_user_ids(session, {student_id})
    """

    if not student_ids:
        return set()

    statement: Any = select(GuardianLink.guardian_id).where(
        GuardianLink.student_id.in_(student_ids),
        GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
    )
    result: Any = await session.execute(statement)

    return set(result.scalars().all())


async def get_group_audience_ids(session: AsyncSession, group_id: UUID) -> set[UUID]:
    """
    Собирает аудиторию группы: студентов, родителей, преподавателей и завуча.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        set[UUID]: UUID всех получателей событий группы.

    Notes:
        Включаются активные студенты, их родители с активной связью, активные
        преподаватели и завуч группы.

    Examples:
        >>> audience = await get_group_audience_ids(session, group_id)
    """
    student_stmt: Any = select(GroupStudent.student_id).where(
        GroupStudent.group_id == group_id,
        GroupStudent.status == GroupStudentStatus.ACTIVE.value,
    )
    student_result: Any = await session.execute(student_stmt)
    student_ids: set[UUID] = set(student_result.scalars().all())
    recipient_ids: set[UUID] = set(student_ids)
    recipient_ids.update(await get_parent_user_ids(session, student_ids))
    teacher_stmt: Any = select(GroupTeacher.teacher_id).where(
        GroupTeacher.group_id == group_id,
        GroupTeacher.unassigned_at.is_(None),
    )
    teacher_result: Any = await session.execute(teacher_stmt)
    recipient_ids.update(teacher_result.scalars().all())
    group_stmt: Any = select(Group.academic_head_id).where(Group.id == group_id)
    group_result: Any = await session.execute(group_stmt)
    head_id: UUID | None = group_result.scalar_one_or_none()

    if head_id is not None:
        recipient_ids.add(head_id)

    return recipient_ids


async def get_student_and_parents_ids(session: AsyncSession, student_id: UUID | None) -> set[UUID]:
    """
    Возвращает студента и его подтверждённых родителей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента или `None`.

    Returns:
        set[UUID]: UUID студента и его родителей.

    Notes:
        Используется событиями финансов, заданий, абонементов и отработок.

    Examples:
        >>> ids = await get_student_and_parents_ids(session, student_id)
    """

    if student_id is None:
        return set()

    recipients: set[UUID] = {student_id}
    recipients.update(await get_parent_user_ids(session, {student_id}))

    return recipients


async def get_moderation_author_ids(session: AsyncSession, event_type: str, payload: dict[str, Any]) -> set[UUID]:
    """
    Определяет авторов/затрагиваемых пользователей для событий модерации.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event_type: Тип события модерации.
        payload: Полезная нагрузка события.

    Returns:
        set[UUID]: UUID получателей или пустое множество.

    Notes:
        Для отзыва уведомляется автор; для оценки — студент-автор и преподаватель.

    Examples:
        >>> ids = await get_moderation_author_ids(session, "review.moderated", payload)
    """

    if event_type == "review.moderated":
        from app.modules.feedback import Review

        review_id: UUID | None = parse_uuid(payload.get("review_id"))

        if review_id is None:
            return set()

        statement: Any = select(Review.author_user_id).where(Review.id == review_id)
        result: Any = await session.execute(statement)
        author_id: UUID | None = result.scalar_one_or_none()

        return {author_id} if author_id is not None else set()

    if event_type == "teacher_rating.moderated":
        from app.modules.feedback import TeacherRating

        rating_id: UUID | None = parse_uuid(payload.get("rating_id"))

        if rating_id is None:
            return set()

        statement = select(TeacherRating.student_id, TeacherRating.teacher_id).where(TeacherRating.id == rating_id)
        result = await session.execute(statement)
        row: Any | None = result.first()

        if row is None:
            return set()

        return {row[0], row[1]}

    return set()


async def resolve_group_event_recipients(session: AsyncSession, payload: dict[str, Any]) -> set[UUID]:
    """
    Возвращает аудиторию группы для события группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payload: Полезная нагрузка события с `group_id`.

    Returns:
        set[UUID]: Получатели группы или пустое множество без `group_id`.

    Notes:
        Используется событиями занятий, тестов и групп.

    Examples:
        >>> ids = await resolve_group_event_recipients(session, payload)
    """
    group_id: UUID | None = parse_uuid(payload.get("group_id"))

    if group_id is None:
        return set()

    return await get_group_audience_ids(session, group_id)


def resolve_missing_link_recipients(payload: dict[str, Any]) -> set[UUID]:
    """
    Возвращает преподавателя и завуча для события пропущенной ссылки.

    Args:
        payload: Полезная нагрузка события.

    Returns:
        set[UUID]: UUID преподавателя и/или завуча.

    Notes:
        Используется событием `lesson.meeting_link_missing`.

    Examples:
        >>> ids = resolve_missing_link_recipients({"teacher_id": "..."})
    """
    recipients: set[UUID] = set()

    for key in ("teacher_id", "academic_head_id"):
        user_id: UUID | None = parse_uuid(payload.get(key))

        if user_id is not None:
            recipients.add(user_id)

    return recipients


def resolve_guardian_recipients(payload: dict[str, Any]) -> set[UUID]:
    """
    Возвращает участников события связи «родитель — студент».

    Args:
        payload: Полезная нагрузка события.

    Returns:
        set[UUID]: UUID студента и/или родителя из payload.

    Notes:
        Используется событиями `guardian.request` и `guardian.confirmed`.

    Examples:
        >>> ids = resolve_guardian_recipients({"student_id": "...", "guardian_id": "..."})
    """
    recipients: set[UUID] = set()

    for key in ("student_id", "guardian_id", "parent_id"):
        candidate: UUID | None = parse_uuid(payload.get(key))

        if candidate is not None:
            recipients.add(candidate)

    return recipients


def resolve_fallback_recipients(payload: dict[str, Any]) -> set[UUID]:
    """
    Собирает получателей из известных ключей UUID в payload.

    Args:
        payload: Полезная нагрузка события.

    Returns:
        set[UUID]: Найденные UUID пользователей.

    Notes:
        Используется для событий, не имеющих отдельного правила получателей.

    Examples:
        >>> ids = resolve_fallback_recipients({"student_id": "..."})
    """
    fallback: set[UUID] = set()

    for key in FALLBACK_RECIPIENT_KEYS:
        candidate: UUID | None = parse_uuid(payload.get(key))

        if candidate is not None:
            fallback.add(candidate)

    return fallback


async def resolve_known_async_recipients(
    session: AsyncSession,
    event_type: str,
    payload: dict[str, Any],
) -> set[UUID] | None:
    """
    Обрабатывает события, требующие запросов к БД для определения получателей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event_type: Тип доменного события.
        payload: Полезная нагрузка события.

    Returns:
        set[UUID] | None: Множество получателей или `None`, если правило
        для события не найдено.

    Notes:
        Покрывает события групп, посещаемости, финансов/учебных событий
        студента и модерации.

    Examples:
        >>> ids = await resolve_known_async_recipients(session, "lesson.reminder", payload)
    """

    if event_type in GROUP_EVENT_TYPES:
        return await resolve_group_event_recipients(session, payload)

    if event_type == ATTENDANCE_PARENT_EVENT_TYPE:
        student_id: UUID | None = parse_uuid(payload.get("student_id"))
        return await get_parent_user_ids(session, {student_id} if student_id is not None else set())

    if event_type in STUDENT_PARENT_EVENT_TYPES:
        return await get_student_and_parents_ids(session, parse_uuid(payload.get("student_id")))

    if event_type in {"review.moderated", "teacher_rating.moderated"}:
        return await get_moderation_author_ids(session, event_type, payload)

    return None


def resolve_known_sync_recipients(event_type: str, payload: dict[str, Any]) -> set[UUID] | None:
    """
    Обрабатывает события с получателями, извлекаемыми из payload.

    Args:
        event_type: Тип доменного события.
        payload: Полезная нагрузка события.

    Returns:
        set[UUID] | None: Множество получателей или `None`, если правило
        для события не найдено.

    Notes:
        Покрывает пропущенную ссылку, назначение лида, связи родителя и
        внутренние события без получателей.

    Examples:
        >>> ids = resolve_known_sync_recipients("lead.assigned", payload)
    """

    if event_type == "lesson.meeting_link_missing":
        return resolve_missing_link_recipients(payload)

    if event_type == "lead.assigned":
        manager_id: UUID | None = parse_uuid(payload.get("manager_id"))
        return {manager_id} if manager_id is not None else set()

    if event_type in {"branch.closing_blocked", "lead.created"}:
        return set()

    if event_type in {"guardian.request", "guardian.confirmed"}:
        return resolve_guardian_recipients(payload)

    return None


async def resolve_event_recipient_ids(
    session: AsyncSession,
    event_type: str,
    payload: dict[str, Any],
) -> set[UUID]:
    """
    Определяет получателей доменного события по его типу и payload.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        event_type: Тип доменного события.
        payload: Полезная нагрузка события (без ПД).

    Returns:
        set[UUID]: UUID пользователей-получателей уведомления.

    Notes:
        События групп уведомляют всю аудиторию группы; финансовые и учебные —
        студента и родителей; внутренние события без получателей возвращают
        пустое множество (и считаются доставленными).

    Examples:
        >>> ids = await resolve_event_recipient_ids(session, "lesson.rescheduled", payload)
    """
    known_async: set[UUID] | None = await resolve_known_async_recipients(session, event_type, payload)

    if known_async is not None:
        return known_async

    known_sync: set[UUID] | None = resolve_known_sync_recipients(event_type, payload)

    if known_sync is not None:
        return known_sync

    return resolve_fallback_recipients(payload)


__all__ = [
    "get_group_audience_ids",
    "get_moderation_author_ids",
    "get_parent_user_ids",
    "get_student_and_parents_ids",
    "parse_uuid",
    "resolve_event_recipient_ids",
    "resolve_fallback_recipients",
    "resolve_group_event_recipients",
    "resolve_guardian_recipients",
    "resolve_known_async_recipients",
    "resolve_known_sync_recipients",
    "resolve_missing_link_recipients",
]
