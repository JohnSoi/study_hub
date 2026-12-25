"""
Общие запросы и проверки доступа модуля schedule.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ForbiddenError,
    NotFoundError,
    UserRole,
)
from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    GroupTeacher,
    GuardianLink,
    GuardianLinkStatus,
    get_active_group_teachers,
    get_group_or_404,
    get_manageable_group,
    get_visible_group,
    group_teacher_is_active,
)
from app.modules.identity import User

from .consts import (
    LESSON_CHANGE_DECISION_ROLES,
    LESSON_HELD_STATUS,
)
from .models import Lesson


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


__all__ = [
    "ensure_group_manage_access",
    "ensure_group_read_access",
    "ensure_group_teaching_access",
    "get_lesson_or_404",
    "get_primary_teacher_id",
    "get_visible_lesson",
    "group_has_held_lessons",
    "guardian_has_active_student_in_group",
    "list_group_lessons_raw",
    "student_is_active_in_group",
]
