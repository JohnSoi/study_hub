"""
Сервисы профилей преподавателей модуля catalog.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
)
from app.modules.identity import User, get_user_by_id

from .consts import TEACHER_PUBLISH_ROLES
from .models import (
    TeacherProfile,
)
from .schemas import (
    TeacherProfileResponse,
    TeacherProfileUpdateRequest,
)
from .utils import (
    apply_teacher_profile_fields,
    build_teacher_profile,
)


async def get_teacher_profile_by_user_id(session: AsyncSession, teacher_id: UUID) -> TeacherProfile | None:
    """
    Возвращает профиль преподавателя по UUID пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID пользователя-преподавателя.

    Returns:
        TeacherProfile | None: Профиль преподавателя или `None`.

    Notes:
        Один пользователь может иметь не более одного профиля.

    Examples:
        >>> profile = await get_teacher_profile_by_user_id(session, teacher_id)
    """
    statement: Any = select(TeacherProfile).where(TeacherProfile.user_id == teacher_id)
    result: Any = await session.execute(statement)

    return cast(TeacherProfile | None, result.scalar_one_or_none())


async def get_teacher_profile_or_404(session: AsyncSession, teacher_id: UUID) -> TeacherProfile:
    """
    Возвращает профиль преподавателя или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID пользователя-преподавателя.

    Returns:
        TeacherProfile: Найденный профиль.

    Raises:
        NotFoundError: Если профиль не существует.

    Notes:
        Используется эндпоинтами профиля и публикации.

    Examples:
        >>> profile = await get_teacher_profile_or_404(session, teacher_id)
    """
    profile: TeacherProfile | None = await get_teacher_profile_by_user_id(session, teacher_id)

    if profile is None:
        raise NotFoundError()

    return profile


async def get_teacher_profile_response(session: AsyncSession, teacher_id: UUID) -> TeacherProfileResponse:
    """
    Возвращает DTO профиля преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID пользователя-преподавателя.

    Returns:
        TeacherProfileResponse: Профиль преподавателя.

    Raises:
        NotFoundError: Если профиль не существует.

    Notes:
        Права чтения проверяются ролью на уровне API.

    Examples:
        >>> response = await get_teacher_profile_response(session, teacher_id)
    """
    profile: TeacherProfile = await get_teacher_profile_or_404(session, teacher_id)

    return TeacherProfileResponse.model_validate(profile)


async def update_teacher_profile(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
    payload: TeacherProfileUpdateRequest,
) -> TeacherProfileResponse:
    """
    Создаёт или обновляет собственный профиль преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель, редактирующий свой профиль.
        teacher_id: UUID преподавателя (должен совпадать с актором).
        payload: Изменяемые поля профиля.

    Returns:
        TeacherProfileResponse: Обновлённый профиль.

    Raises:
        ForbiddenError: Если актор пытается редактировать чужой профиль.
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если целевой пользователь не преподаватель или
            при создании не передан `display_name`.

    Notes:
        Флаг публичности через этот метод изменить нельзя.

    Examples:
        >>> profile = await update_teacher_profile(session, actor, teacher_id, payload)
    """

    if actor.id != teacher_id:
        raise ForbiddenError()

    target: User | None = await get_user_by_id(session, teacher_id)

    if target is None:
        raise NotFoundError()

    if target.role != UserRole.TEACHER.value:
        raise UnprocessableError("Профиль доступен только преподавателю.", code="not_teacher")

    profile: TeacherProfile | None = await get_teacher_profile_by_user_id(session, teacher_id)

    if profile is None:
        profile = build_teacher_profile(teacher_id, payload)
        session.add(profile)
    else:
        apply_teacher_profile_fields(profile, payload)

    await session.commit()
    await session.refresh(profile)
    await invalidate_public_catalog_cache()

    return TeacherProfileResponse.model_validate(profile)


async def set_teacher_profile_publication(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
    *,
    publish: bool,
) -> TeacherProfileResponse:
    """
    Публикует или скрывает профиль преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или завуч.
        teacher_id: UUID преподавателя.
        publish: `True` для публикации, `False` для скрытия.

    Returns:
        TeacherProfileResponse: Обновлённый профиль.

    Raises:
        ForbiddenError: Если роль актора не может публиковать профили.
        NotFoundError: Если профиль не существует.

    Notes:
        Фиксирует `published_by` и `published_at`; преподаватель не может
        публиковать профиль сам (`403`).

    Examples:
        >>> profile = await set_teacher_profile_publication(session, actor, teacher_id, publish=True)
    """
    allowed_roles: frozenset[str] = frozenset(role.value for role in TEACHER_PUBLISH_ROLES)

    if actor.role not in allowed_roles:
        raise ForbiddenError()

    profile: TeacherProfile = await get_teacher_profile_or_404(session, teacher_id)
    profile.is_public = publish
    profile.published_by = actor.id
    profile.published_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(profile)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.TEACHER_PROFILE_PUBLISHED if publish else AuditEvent.TEACHER_PROFILE_UNPUBLISHED,
        actor_id=actor.id,
        entity_type="teacher_profile",
        entity_id=teacher_id,
    )

    return TeacherProfileResponse.model_validate(profile)


__all__ = [
    "get_teacher_profile_by_user_id",
    "get_teacher_profile_or_404",
    "get_teacher_profile_response",
    "set_teacher_profile_publication",
    "update_teacher_profile",
]
