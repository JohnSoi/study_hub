"""
Публичные сервисы чтения каталога курсов и преподавателей.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import (
    Course,
    SubscriptionPlan,
    TeacherProfile,
)
from .types import CourseStatus


async def list_public_courses(session: AsyncSession) -> list[Course]:
    """
    Возвращает опубликованные публичные курсы.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[Course]: Курсы со статусом `published` и `is_public=True`.

    Notes:
        Используется публичным каталогом; служебные поля в DTO не попадают.

    Examples:
        >>> courses = await list_public_courses(session)
    """
    statement: Any = (
        select(Course)
        .where(Course.status == CourseStatus.PUBLISHED.value, Course.is_public.is_(True))
        .order_by(Course.title)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_public_course_by_id(session: AsyncSession, course_id: UUID) -> Course | None:
    """
    Возвращает публичный курс по UUID или `None`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        Course | None: Публичный опубликованный курс или `None`.

    Notes:
        Курс без `is_public` или не в статусе `published` не возвращается.

    Examples:
        >>> course = await get_public_course_by_id(session, course_id)
    """
    statement: Any = select(Course).where(
        Course.id == course_id,
        Course.status == CourseStatus.PUBLISHED.value,
        Course.is_public.is_(True),
    )
    result: Any = await session.execute(statement)

    return cast(Course | None, result.scalar_one_or_none())


async def get_public_course_by_slug(session: AsyncSession, slug: str) -> Course | None:
    """
    Возвращает публичный курс по slug без учёта регистра.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        slug: Slug курса.

    Returns:
        Course | None: Публичный опубликованный курс или `None`.

    Notes:
        Скрытые и черновые курсы возвращают `None`.

    Examples:
        >>> course = await get_public_course_by_slug(session, "english-b1")
    """
    statement: Any = select(Course).where(
        func.lower(Course.slug) == slug.lower(),
        Course.status == CourseStatus.PUBLISHED.value,
        Course.is_public.is_(True),
    )
    result: Any = await session.execute(statement)

    return cast(Course | None, result.scalar_one_or_none())


async def list_active_course_subscription_plans(
    session: AsyncSession,
    course_id: UUID,
) -> list[SubscriptionPlan]:
    """
    Возвращает активные действующие тарифы курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        list[SubscriptionPlan]: Активные тарифы в пределах срока действия.

    Notes:
        Фильтрация по публичности филиала выполняется публичным сервисом.

    Examples:
        >>> plans = await list_active_course_subscription_plans(session, course_id)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(SubscriptionPlan)
        .where(
            SubscriptionPlan.course_id == course_id,
            SubscriptionPlan.is_active.is_(True),
            (SubscriptionPlan.valid_from.is_(None)) | (SubscriptionPlan.valid_from <= now),
            (SubscriptionPlan.valid_to.is_(None)) | (SubscriptionPlan.valid_to > now),
        )
        .order_by(SubscriptionPlan.price_minor)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_public_teacher_profiles(session: AsyncSession) -> list[TeacherProfile]:
    """
    Возвращает опубликованные профили преподавателей.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[TeacherProfile]: Профили с `is_public=True` и заполненным `published_at`.

    Notes:
        Дополнительная проверка наличия публичной активности выполняется
        публичным сервисом.

    Examples:
        >>> profiles = await list_public_teacher_profiles(session)
    """
    statement: Any = (
        select(TeacherProfile)
        .where(TeacherProfile.is_public.is_(True), TeacherProfile.published_at.is_not(None))
        .order_by(TeacherProfile.display_name)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_public_teacher_profile(session: AsyncSession, teacher_id: UUID) -> TeacherProfile | None:
    """
    Возвращает опубликованный профиль преподавателя по UUID пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        TeacherProfile | None: Опубликованный профиль или `None`.

    Notes:
        Неопубликованные профили не раскрываются.

    Examples:
        >>> profile = await get_public_teacher_profile(session, teacher_id)
    """
    statement: Any = select(TeacherProfile).where(
        TeacherProfile.user_id == teacher_id,
        TeacherProfile.is_public.is_(True),
        TeacherProfile.published_at.is_not(None),
    )
    result: Any = await session.execute(statement)

    return cast(TeacherProfile | None, result.scalar_one_or_none())


async def get_public_teacher_profiles_by_ids(
    session: AsyncSession,
    teacher_ids: frozenset[UUID],
) -> list[TeacherProfile]:
    """
    Возвращает опубликованные профили преподавателей по множеству UUID.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_ids: Множество UUID преподавателей.

    Returns:
        list[TeacherProfile]: Найденные опубликованные профили.

    Notes:
        При пустом множестве возвращает пустой список без запроса к БД.

    Examples:
        >>> profiles = await get_public_teacher_profiles_by_ids(session, teacher_ids)
    """

    if not teacher_ids:
        return []

    statement: Any = (
        select(TeacherProfile)
        .where(
            TeacherProfile.user_id.in_(teacher_ids),
            TeacherProfile.is_public.is_(True),
            TeacherProfile.published_at.is_not(None),
        )
        .order_by(TeacherProfile.display_name)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


__all__ = [
    "get_public_course_by_id",
    "get_public_course_by_slug",
    "get_public_teacher_profile",
    "get_public_teacher_profiles_by_ids",
    "list_active_course_subscription_plans",
    "list_public_courses",
    "list_public_teacher_profiles",
]
