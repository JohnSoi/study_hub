"""
Вспомогательные функции модуля catalog: slug курса и переупорядочивание плана.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ConflictError, InvalidSlugError, NotFoundError, UnprocessableError, slugify, validate_slug
from app.modules.identity import User, get_user_by_id

from .models import Course, CoursePlanItem, TeacherProfile
from .schemas import CourseUpdateRequest, TeacherProfileUpdateRequest


async def course_slug_exists(session: AsyncSession, slug: str) -> bool:
    """
    Проверяет занятость slug курса без учёта регистра.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        slug: Проверяемый slug.

    Returns:
        bool: `True`, если курс с таким slug уже существует.

    Notes:
        Использует функциональный индекс по `lower(slug)`.

    Examples:
        >>> exists = await course_slug_exists(session, "english-b1")
    """
    statement: Any = select(Course.id).where(func.lower(Course.slug) == slug.lower()).limit(1)
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def generate_unique_course_slug(
    session: AsyncSession,
    title: str,
    requested_slug: str | None,
) -> str:
    """
    Возвращает уникальный slug курса: проверяет переданный или генерирует из названия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        title: Название курса для генерации slug.
        requested_slug: Желаемый slug или `None`.

    Returns:
        str: Валидный уникальный slug длиной до 64 символов.

    Raises:
        InvalidSlugError: Если переданный slug невалиден или зарезервирован.
        ConflictError: Если переданный slug уже занят.

    Notes:
        При генерации из названия добавляется суффикс `-course` при слишком коротком
        или зарезервированном результате и числовой суффикс при коллизии.

    Examples:
        >>> slug = await generate_unique_course_slug(session, "Английский B1", None)
    """

    if requested_slug is not None:
        candidate: str = validate_slug(requested_slug.lower())

        if await course_slug_exists(session, candidate):
            raise ConflictError("Slug курса уже занят.", code="slug_taken")

        return candidate

    base: str = slugify(title)

    try:
        validate_slug(base)
    except InvalidSlugError:
        base = f"{base}-course"[:64].strip("-")
        validate_slug(base)

    candidate = base
    suffix: int = 2

    while await course_slug_exists(session, candidate):
        suffix_text: str = str(suffix)
        max_base_length: int = 64 - len(suffix_text) - 1
        candidate = f"{base[:max_base_length].rstrip('-')}-{suffix_text}"
        suffix += 1

    return candidate


async def renumber_course_plan_items(session: AsyncSession, course_id: UUID) -> None:
    """
    Перенумеровывает темы плана курса от 1 до N без пропусков.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Notes:
        Использует временные позиции, чтобы не нарушать уникальность `(course_id, position)`.

    Examples:
        >>> await renumber_course_plan_items(session, course_id)
    """
    statement: Any = (
        select(CoursePlanItem).where(CoursePlanItem.course_id == course_id).order_by(CoursePlanItem.position)
    )
    result: Any = await session.execute(statement)
    items: list[CoursePlanItem] = list(result.scalars().all())
    offset: int = len(items) + 100

    for index, item in enumerate(items):
        item.position = offset + index

    await session.flush()

    for index, item in enumerate(items):
        item.position = index + 1

    await session.flush()


async def move_plan_item(
    session: AsyncSession,
    course_id: UUID,
    item_id: UUID,
    new_position: int,
) -> None:
    """
    Перемещает тему плана на новую позицию со сдвигом остальных тем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.
        item_id: UUID перемещаемой темы.
        new_position: Новая позиция (1..N).

    Raises:
        UnprocessableError: Если новая позиция вне диапазона 1..N.

    Notes:
        Использует временные позиции для обхода уникального ограничения.

    Examples:
        >>> await move_plan_item(session, course_id, item_id, 1)
    """
    statement: Any = (
        select(CoursePlanItem).where(CoursePlanItem.course_id == course_id).order_by(CoursePlanItem.position)
    )
    result: Any = await session.execute(statement)
    items: list[CoursePlanItem] = list(result.scalars().all())
    count: int = len(items)
    target: CoursePlanItem | None = next((item for item in items if item.id == item_id), None)

    if target is None:
        raise UnprocessableError("Тема плана не найдена.", code="plan_item_not_found")

    if not 1 <= new_position <= count:
        raise UnprocessableError("Позиция вне диапазона плана.", code="plan_order_violation")

    reordered: list[CoursePlanItem] = [item for item in items if item.id != item_id]
    reordered.insert(new_position - 1, target)
    offset: int = count + 200

    for index, item in enumerate(reordered):
        item.position = offset + index

    await session.flush()

    for index, item in enumerate(reordered):
        item.position = index + 1

    await session.flush()


async def validate_course_update_slug(
    session: AsyncSession,
    course: Course,
    slug_value: str,
) -> str:
    """
    Проверяет и нормализует новый slug курса при обновлении.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course: Изменяемый курс.
        slug_value: Новый slug.

    Returns:
        str: Валидный уникальный slug в нижнем регистре.

    Raises:
        InvalidSlugError: Если slug невалиден или зарезервирован.
        ConflictError: Если slug уже занят другим курсом.

    Notes:
        Исключает текущий курс из проверки уникальности.

    Examples:
        >>> slug = await validate_course_update_slug(session, course, "new-slug")
    """
    candidate: str = validate_slug(slug_value.lower())
    statement: Any = select(Course.id).where(
        func.lower(Course.slug) == candidate,
        Course.id != course.id,
    )
    result: Any = await session.execute(statement)

    if result.scalar_one_or_none() is not None:
        raise ConflictError("Slug курса уже занят.", code="slug_taken")

    return candidate


async def validate_course_owner(session: AsyncSession, owner_value: UUID | None) -> None:
    """
    Проверяет существование пользователя-владельца курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        owner_value: UUID владельца или `None`.

    Raises:
        NotFoundError: Если пользователь не найден.

    Notes:
        Вызывается администратором при явной смене владельца курса.

    Examples:
        >>> await validate_course_owner(session, owner_id)
    """

    if owner_value is None:
        return

    owner: User | None = await get_user_by_id(session, owner_value)

    if owner is None:
        raise NotFoundError()


def apply_course_update_fields(
    course: Course,
    payload: CourseUpdateRequest,
    updates: dict[str, Any],
) -> None:
    """
    Применяет к модели курса нормализованные скалярные поля обновления.

    Args:
        course: Изменяемый курс.
        payload: Исходная схема обновления (для enum-значений).
        updates: Словарь полей после исключения служебных ключей.

    Notes:
        Не выполняет commit; используется сервисом обновления курса.

    Examples:
        >>> apply_course_update_fields(course, payload, updates)
    """

    for field_name in (
        "title",
        "description",
        "is_public",
        "lesson_duration_minutes",
        "allowed_start_times",
        "meeting_link_lead_minutes",
    ):
        if field_name in updates:
            setattr(course, field_name, updates[field_name])

    if "status" in updates and payload.status is not None:
        course.status = payload.status.value

    if "delivery" in updates and payload.delivery is not None:
        course.delivery = payload.delivery.value


def build_teacher_profile(teacher_id: UUID, payload: TeacherProfileUpdateRequest) -> TeacherProfile:
    """
    Создаёт ORM-объект профиля преподавателя из запроса.

    Args:
        teacher_id: UUID преподавателя.
        payload: Поля профиля.

    Returns:
        TeacherProfile: Новый непубличный профиль преподавателя.

    Raises:
        UnprocessableError: Если не передан `display_name`.

    Notes:
        Профиль создаётся неопубликованным; публикация отдельная операция.

    Examples:
        >>> profile = build_teacher_profile(teacher_id, payload)
    """

    if payload.display_name is None:
        raise UnprocessableError("Укажите display_name для профиля.", code="display_name_required")

    return TeacherProfile(
        user_id=teacher_id,
        display_name=payload.display_name.strip(),
        bio=payload.bio,
        photo_key=payload.photo_key,
        is_public=False,
    )


def apply_teacher_profile_fields(profile: TeacherProfile, payload: TeacherProfileUpdateRequest) -> None:
    """
    Применяет переданные поля к существующему профилю преподавателя.

    Args:
        profile: Изменяемый профиль.
        payload: Схема обновления с `model_fields_set`.

    Notes:
        Учитывает только явно переданные поля, позволяя очищать `bio`/`photo_key`.

    Examples:
        >>> apply_teacher_profile_fields(profile, payload)
    """
    fields_set: set[str] = set(payload.model_fields_set)

    if "display_name" in fields_set and payload.display_name is not None:
        profile.display_name = payload.display_name.strip()

    if "bio" in fields_set:
        profile.bio = payload.bio

    if "photo_key" in fields_set:
        profile.photo_key = payload.photo_key


__all__ = [
    "apply_course_update_fields",
    "apply_teacher_profile_fields",
    "build_teacher_profile",
    "course_slug_exists",
    "generate_unique_course_slug",
    "move_plan_item",
    "renumber_course_plan_items",
    "validate_course_owner",
    "validate_course_update_slug",
]
