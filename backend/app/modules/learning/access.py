"""
Проверки доступа и валидация связей модуля learning.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ForbiddenError, NotFoundError, UnprocessableError, UserRole
from app.modules.catalog import get_course_or_404, get_plan_item_or_404
from app.modules.groups import (
    Group,
    get_active_enrollment,
    get_group_or_404,
    get_manageable_group,
    get_visible_group,
    group_teacher_is_active,
)
from app.modules.identity import User

from .consts import LEARNING_WRITE_ROLES
from .models import CourseModule


async def ensure_learning_group_writer(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
) -> Group:
    """
    Проверяет право добавлять учебный контент в группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group_id: UUID группы.

    Returns:
        Group: Группа с правом изменения контента.

    Raises:
        NotFoundError: Если группа не видима пользователю или преподаватель
            не назначен на неё.
        ForbiddenError: Если роль не может создавать учебный контент или
            нет `manage`-доступа к филиалу группы.

    Notes:
        Админ, директор и завуч проходят проверку `get_manageable_group`;
        преподаватель — только при активном назначении на группу.

    Examples:
        >>> group = await ensure_learning_group_writer(session, actor, group_id)
    """
    write_roles: frozenset[str] = frozenset(role.value for role in LEARNING_WRITE_ROLES)

    if actor.role not in write_roles:
        raise ForbiddenError()

    if actor.role == UserRole.TEACHER.value:
        group: Group = await get_group_or_404(session, group_id)

        if not await group_teacher_is_active(session, group.id, actor.id):
            raise NotFoundError()

        return group

    return await get_manageable_group(session, actor, group_id)


async def ensure_learning_group_reader(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
) -> Group:
    """
    Проверяет право читать учебный контент группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        group_id: UUID группы.

    Returns:
        Group: Доступная группа.

    Raises:
        NotFoundError: Если группа не видима сотруднику или студент не зачислен
            в неё.
        ForbiddenError: Если роль не имеет доступа к учебному контенту.

    Notes:
        Доступ есть у администратора, директора, завуча, преподавателя группы
        и активного студента группы. Родители и менеджеры доступа не имеют.

    Examples:
        >>> group = await ensure_learning_group_reader(session, actor, group_id)
    """
    group: Group = await get_group_or_404(session, group_id)

    if actor.role in {
        UserRole.ADMIN.value,
        UserRole.DIRECTOR.value,
        UserRole.ACADEMIC_HEAD.value,
        UserRole.TEACHER.value,
    }:
        await get_visible_group(session, actor, group.id)
        return group

    if actor.role == UserRole.STUDENT.value:
        enrollment = await get_active_enrollment(session, group.id, actor.id)

        if enrollment is None:
            raise NotFoundError()

        return group

    raise ForbiddenError()


async def ensure_student_active_in_group(session: AsyncSession, actor: User, group: Group) -> None:
    """
    Проверяет, что студент активно зачислен в группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный студент.
        group: Группа.

    Raises:
        NotFoundError: Если студент не зачислен в группу или уже выбыл.

    Notes:
        Используется при сдаче заданий и прохождении тестов.

    Examples:
        >>> await ensure_student_active_in_group(session, actor, group)
    """
    enrollment = await get_active_enrollment(session, group.id, actor.id)

    if enrollment is None:
        raise NotFoundError()


async def validate_plan_item_for_course(session: AsyncSession, plan_item_id: UUID | None, course_id: UUID) -> None:
    """
    Проверяет, что тема плана относится к курсу группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        plan_item_id: UUID темы плана или `None`.
        course_id: UUID курса группы.

    Raises:
        NotFoundError: Если тема плана не существует.
        UnprocessableError: Если тема относится к другому курсу.

    Notes:
        При `None` проверка пропускается.

    Examples:
        >>> await validate_plan_item_for_course(session, plan_item_id, course_id)
    """

    if plan_item_id is None:
        return

    plan_item = await get_plan_item_or_404(session, plan_item_id)

    if plan_item.course_id != course_id:
        raise UnprocessableError("Тема плана относится к другому курсу.", code="plan_item_course_mismatch")


async def validate_course_module(session: AsyncSession, module_id: UUID | None, course_id: UUID) -> None:
    """
    Проверяет, что модуль относится к курсу группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        module_id: UUID модуля курса или `None`.
        course_id: UUID курса группы.

    Raises:
        NotFoundError: Если модуль не существует.
        UnprocessableError: Если модуль относится к другому курсу.

    Notes:
        При `None` проверка пропускается.

    Examples:
        >>> await validate_course_module(session, module_id, course_id)
    """

    if module_id is None:
        return

    module: CourseModule | None = await get_course_module_by_id(session, module_id)

    if module is None:
        raise NotFoundError()

    if module.course_id != course_id:
        raise UnprocessableError("Модуль относится к другому курсу.", code="module_course_mismatch")


async def get_course_module_by_id(session: AsyncSession, module_id: UUID) -> CourseModule | None:
    """
    Возвращает модуль курса по UUID или `None`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        module_id: UUID модуля.

    Returns:
        CourseModule | None: Найденный модуль или `None`.

    Notes:
        Используется валидацией привязки материалов к модулю.

    Examples:
        >>> module = await get_course_module_by_id(session, module_id)
    """
    statement: Any = select(CourseModule).where(CourseModule.id == module_id)
    result: Any = await session.execute(statement)
    module: CourseModule | None = result.scalar_one_or_none()

    return module


async def get_course_for_module_creation(session: AsyncSession, course_id: UUID) -> Any:
    """
    Возвращает курс для создания модуля или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        Any: ORM-модель курса.

    Raises:
        NotFoundError: Если курс не существует.

    Notes:
        Делегирует проверку публичному сервису каталога.

    Examples:
        >>> course = await get_course_for_module_creation(session, course_id)
    """

    return await get_course_or_404(session, course_id)


__all__ = [
    "ensure_learning_group_reader",
    "ensure_learning_group_writer",
    "ensure_student_active_in_group",
    "get_course_for_module_creation",
    "get_course_module_by_id",
    "validate_course_module",
    "validate_plan_item_for_course",
]
