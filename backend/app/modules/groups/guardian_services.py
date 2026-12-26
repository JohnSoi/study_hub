"""
Сервисы связей «родитель/куратор — студент»: запрос, подтверждение, отзыв и список.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ConflictError, NotFoundError, UserRole
from app.modules.identity import User, get_user_by_email, get_user_by_id
from app.modules.organization import VisibleBranches, resolve_visible_branches

from .models import Group, GroupStudent, GuardianLink
from .schemas import GuardianLinkCreateRequest, GuardianLinkResponse
from .types import GuardianLinkStatus


async def build_guardian_link_response(
    session: AsyncSession,
    link: GuardianLink,
) -> GuardianLinkResponse:
    """
    Собирает DTO связи с ФИО родителя и студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        link: ORM-модель связи.

    Returns:
        GuardianLinkResponse: Представление связи для API.

    Notes:
        Выполняет до двух запросов пользователей по идентификаторам; email не
        раскрывается, возвращаются только ФИО участников.

    Examples:
        >>> response = await build_guardian_link_response(session, link)
    """
    guardian: User | None = await get_user_by_id(session, link.guardian_id)
    student: User | None = await get_user_by_id(session, link.student_id)

    return GuardianLinkResponse(
        id=link.id,
        guardian_id=link.guardian_id,
        guardian_full_name=guardian.full_name if guardian is not None else "",
        student_id=link.student_id,
        student_full_name=student.full_name if student is not None else "",
        relation=link.relation,
        status=GuardianLinkStatus(link.status),
        confirmed_at=link.confirmed_at,
        created_at=link.created_at,
    )


async def get_guardian_link_or_404(session: AsyncSession, link_id: UUID) -> GuardianLink:
    """
    Возвращает связь по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        link_id: UUID связи.

    Returns:
        GuardianLink: Найденная связь.

    Raises:
        NotFoundError: Если связь не существует.

    Notes:
        Используется подтверждением и отзывом связи.

    Examples:
        >>> link = await get_guardian_link_or_404(session, link_id)
    """
    statement: Any = select(GuardianLink).where(GuardianLink.id == link_id)
    result: Any = await session.execute(statement)
    link: GuardianLink | None = result.scalar_one_or_none()

    if link is None:
        raise NotFoundError()

    return link


async def director_visible_student_ids(session: AsyncSession, actor: User) -> set[UUID]:
    """
    Возвращает студентов, связанных с видимыми филиалами директора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.

    Returns:
        set[UUID]: UUID студентов из групп видимых филиалов.

    Notes:
        Используется для фильтрации списка связей директором.

    Examples:
        >>> student_ids = await director_visible_student_ids(session, actor)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.visible:
        return set()

    statement: Any = (
        select(GroupStudent.student_id)
        .join(Group, Group.id == GroupStudent.group_id)
        .where(Group.branch_id.in_(scope.visible))
        .distinct()
    )
    result: Any = await session.execute(statement)

    return {UUID(str(value)) for value in result.scalars().all()}


async def list_guardian_links(session: AsyncSession, actor: User) -> list[GuardianLinkResponse]:
    """
    Возвращает связи согласно роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.

    Returns:
        list[GuardianLinkResponse]: Связи от новых к старым.

    Notes:
        Родитель видит свои связи, студент — связи, где он студент; администратор —
        все; директор — связи студентов видимых филиалов.

    Examples:
        >>> links = await list_guardian_links(session, actor)
    """
    statement: Any = select(GuardianLink).order_by(GuardianLink.created_at.desc())

    if actor.role == UserRole.PARENT.value:
        statement = statement.where(GuardianLink.guardian_id == actor.id)
    elif actor.role == UserRole.STUDENT.value:
        statement = statement.where(GuardianLink.student_id == actor.id)
    elif actor.role == UserRole.DIRECTOR.value:
        visible_students: set[UUID] = await director_visible_student_ids(session, actor)

        if not visible_students:
            return []

        statement = statement.where(GuardianLink.student_id.in_(visible_students))

    result: Any = await session.execute(statement)
    links: list[GuardianLink] = list(result.scalars().all())
    responses: list[GuardianLinkResponse] = []

    for link in links:
        responses.append(await build_guardian_link_response(session, link))

    return responses


async def create_guardian_link(
    session: AsyncSession,
    actor: User,
    payload: GuardianLinkCreateRequest,
) -> GuardianLinkResponse:
    """
    Создаёт запрос связи родителя со студентом по email.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Родитель или куратор.
        payload: Email студента и тип связи.

    Returns:
        GuardianLinkResponse: Созданная связь в статусе `pending`.

    Raises:
        NotFoundError: Если студент с указанным email не найден.
        ConflictError: Если активная или ожидающая связь с этим студентом уже есть.

    Notes:
        Подтверждение выполняет сам студент; связь становится `active` после
        подтверждения.

    Examples:
        >>> link = await create_guardian_link(session, parent, payload)
    """
    student: User | None = await get_user_by_email(session, payload.student_email)

    if student is None or student.role != UserRole.STUDENT.value:
        raise NotFoundError()

    existing_stmt: Any = (
        select(GuardianLink.id)
        .where(
            GuardianLink.guardian_id == actor.id,
            GuardianLink.student_id == student.id,
            GuardianLink.status.in_((GuardianLinkStatus.PENDING.value, GuardianLinkStatus.ACTIVE.value)),
        )
        .limit(1)
    )
    existing_result: Any = await session.execute(existing_stmt)

    if existing_result.scalar_one_or_none() is not None:
        raise ConflictError("Связь с этим студентом уже существует.", code="guardian_link_exists")

    link: GuardianLink = GuardianLink(
        guardian_id=actor.id,
        student_id=student.id,
        relation=payload.relation.strip() or "parent",
        status=GuardianLinkStatus.PENDING.value,
    )
    session.add(link)
    await session.commit()
    await session.refresh(link)

    return await build_guardian_link_response(session, link)


async def confirm_guardian_link(
    session: AsyncSession,
    actor: User,
    link_id: UUID,
) -> GuardianLinkResponse:
    """
    Подтверждает связь студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, подтверждающий связь.
        link_id: UUID связи.

    Returns:
        GuardianLinkResponse: Связь в статусе `active`.

    Raises:
        NotFoundError: Если связь не найдена или принадлежит другому студенту.
        ConflictError: Если связь не находится в статусе `pending`.

    Notes:
        Фиксирует `confirmed_at` текущим моментом UTC.

    Examples:
        >>> link = await confirm_guardian_link(session, student, link_id)
    """
    link: GuardianLink = await get_guardian_link_or_404(session, link_id)

    if link.student_id != actor.id:
        raise NotFoundError()

    if link.status != GuardianLinkStatus.PENDING.value:
        raise ConflictError("Связь уже подтверждена или отозвана.", code="guardian_link_not_pending")

    link.status = GuardianLinkStatus.ACTIVE.value
    link.confirmed_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(link)

    return await build_guardian_link_response(session, link)


async def revoke_guardian_link(session: AsyncSession, actor: User, link_id: UUID) -> None:
    """
    Отзывает связь родителем, студентом, администратором или директором.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, отзывающий связь.
        link_id: UUID связи.

    Returns:
        None: Функция ничего не возвращает.

    Raises:
        NotFoundError: Если связь не найдена или недоступна пользователю.

    Notes:
        Отзыв идемпотентен: повторный запрос для уже отозванной связи возвращает
        `204` без ошибки. Отозванная связь освобождает уникальную активную пару.

    Examples:
        >>> await revoke_guardian_link(session, parent, link_id)
    """
    link: GuardianLink = await get_guardian_link_or_404(session, link_id)

    if actor.role == UserRole.PARENT.value and link.guardian_id != actor.id:
        raise NotFoundError()

    if actor.role == UserRole.STUDENT.value and link.student_id != actor.id:
        raise NotFoundError()

    if actor.role == UserRole.DIRECTOR.value:
        visible_students: set[UUID] = await director_visible_student_ids(session, actor)

        if link.student_id not in visible_students:
            raise NotFoundError()

    if link.status == GuardianLinkStatus.REVOKED.value:
        return

    link.status = GuardianLinkStatus.REVOKED.value
    await session.commit()


__all__ = [
    "build_guardian_link_response",
    "confirm_guardian_link",
    "create_guardian_link",
    "director_visible_student_ids",
    "get_guardian_link_or_404",
    "list_guardian_links",
    "revoke_guardian_link",
]
