"""
Сервисы курсов, планов и тарифов модуля catalog.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    VisibleBranches,
    ensure_branch_open,
    get_manageable_branch,
    resolve_visible_branches,
)

from .consts import COURSE_OWNER_WRITE_ROLES
from .models import (
    Course,
    CoursePlanItem,
    CoursePlanVersion,
    CourseTranslation,
    SubscriptionPlan,
)
from .schemas import (
    CourseCreateRequest,
    CourseDetailResponse,
    CoursePlanItemCreateRequest,
    CoursePlanItemResponse,
    CoursePlanItemUpdateRequest,
    CoursePlanVersionResponse,
    CourseResponse,
    CourseTranslationInput,
    CourseTranslationResponse,
    CourseUpdateRequest,
    SubscriptionPlanCreateRequest,
)
from .utils import (
    apply_course_update_fields,
    generate_unique_course_slug,
    move_plan_item,
    renumber_course_plan_items,
    validate_course_owner,
    validate_course_update_slug,
)


def ensure_course_writer(user: User, course: Course | None = None) -> None:
    """
    Проверяет право пользователя создавать или изменять курс.

    Args:
        user: Пользователь, выполняющий операцию.
        course: Изменяемый курс или `None` при создании.

    Raises:
        ForbiddenError: Если роль пользователя не позволяет изменять курсы
            или пользователь не является владельцем курса.

    Notes:
        Администратор может изменять любой курс; директор и завуч — только
        созданные ими курсы (по `owner_id`).

    Examples:
        >>> ensure_course_writer(user, course)
    """

    if user.role == UserRole.ADMIN.value:
        return

    owner_roles: frozenset[str] = frozenset(role.value for role in COURSE_OWNER_WRITE_ROLES)

    if user.role in owner_roles and (course is None or course.owner_id == user.id):
        return

    raise ForbiddenError()


async def get_course_or_404(session: AsyncSession, course_id: UUID) -> Course:
    """
    Возвращает курс по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        Course: Найденный курс.

    Raises:
        NotFoundError: Если курс не существует.

    Notes:
        Используется внутренними эндпоинтами курсов и планов.

    Examples:
        >>> course = await get_course_or_404(session, course_id)
    """
    statement: Any = select(Course).where(Course.id == course_id)
    result: Any = await session.execute(statement)
    course: Course | None = result.scalar_one_or_none()

    if course is None:
        raise NotFoundError()

    return course


async def list_courses(session: AsyncSession) -> list[Course]:
    """
    Возвращает все курсы в порядке создания.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[Course]: Курсы каталога.

    Notes:
        Доступ контролируется ролью на уровне API.

    Examples:
        >>> courses = await list_courses(session)
    """
    statement: Any = select(Course).order_by(Course.created_at.desc())
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def upsert_course_translations(
    session: AsyncSession,
    course_id: UUID,
    translations: list[CourseTranslationInput],
) -> None:
    """
    Создаёт или обновляет переводы курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.
        translations: Список переводов.

    Raises:
        UnprocessableError: Если в запросе есть дублирующиеся локали.

    Notes:
        Не выполняет commit; изменения фиксируются вызывающим сервисом.

    Examples:
        >>> await upsert_course_translations(session, course_id, translations)
    """
    locales: list[str] = [translation.locale.value for translation in translations]

    if len(locales) != len(set(locales)):
        raise UnprocessableError("Локали переводов не должны повторяться.", code="duplicate_locale")

    statement: Any = select(CourseTranslation).where(CourseTranslation.course_id == course_id)
    result: Any = await session.execute(statement)
    existing: dict[str, CourseTranslation] = {translation.locale: translation for translation in result.scalars().all()}

    for translation in translations:
        locale_value: str = translation.locale.value
        current: CourseTranslation | None = existing.get(locale_value)

        if current is None:
            session.add(
                CourseTranslation(
                    course_id=course_id,
                    locale=locale_value,
                    title=translation.title,
                    description=translation.description,
                )
            )
        else:
            current.title = translation.title
            current.description = translation.description

    await session.flush()


async def build_course_detail(session: AsyncSession, course: Course) -> CourseDetailResponse:
    """
    Собирает детальное представление курса с переводами и планом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course: ORM-модель курса.

    Returns:
        CourseDetailResponse: Курс с переводами и упорядоченными темами плана.

    Notes:
        Темы плана сортируются по `position`.

    Examples:
        >>> detail = await build_course_detail(session, course)
    """
    translations: list[CourseTranslation] = await get_course_translations(session, course.id)
    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, course.id)
    base: CourseResponse = CourseResponse.model_validate(course)
    detail: CourseDetailResponse = CourseDetailResponse(
        **base.model_dump(),
        translations=[CourseTranslationResponse.model_validate(item) for item in translations],
        plan_items=[CoursePlanItemResponse.model_validate(item) for item in plan_items],
    )

    return detail


async def create_course(
    session: AsyncSession,
    actor: User,
    payload: CourseCreateRequest,
) -> CourseDetailResponse:
    """
    Создаёт новый курс с переводами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, создающий курс.
        payload: Данные нового курса.

    Returns:
        CourseDetailResponse: Созданный курс с деталями.

    Raises:
        ForbiddenError: Если роль актора не позволяет создавать курсы.
        NotFoundError: Если указанный владелец курса не найден.

    Notes:
        Владельцем по умолчанию становится создатель; администратор может
        указать другого владельца через `owner_id`.

    Examples:
        >>> detail = await create_course(session, actor, payload)
    """
    ensure_course_writer(actor)
    owner_id: UUID = payload.owner_id if actor.role == UserRole.ADMIN.value and payload.owner_id else actor.id

    if payload.owner_id is not None and actor.role == UserRole.ADMIN.value:
        owner: User | None = await get_user_by_id(session, payload.owner_id)

        if owner is None:
            raise NotFoundError()

    slug: str = await generate_unique_course_slug(session, payload.title, payload.slug)
    course: Course = Course(
        slug=slug,
        title=payload.title.strip(),
        description=payload.description,
        owner_id=owner_id,
        status=payload.status.value,
        is_public=payload.is_public,
        delivery=payload.delivery.value,
        lesson_duration_minutes=payload.lesson_duration_minutes,
        allowed_start_times=list(payload.allowed_start_times),
        meeting_link_lead_minutes=payload.meeting_link_lead_minutes,
        created_via="web",
    )
    session.add(course)
    await session.flush()
    await upsert_course_translations(session, course.id, payload.translations)
    await session.commit()
    await session.refresh(course)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_CREATED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=course.id,
        details={"status": course.status, "is_public": course.is_public},
    )

    return await build_course_detail(session, course)


async def update_course(
    session: AsyncSession,
    actor: User,
    course: Course,
    payload: CourseUpdateRequest,
) -> CourseDetailResponse:
    """
    Обновляет курс и его переводы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, изменяющий курс.
        course: Изменяемый курс.
        payload: Изменяемые поля курса.

    Returns:
        CourseDetailResponse: Обновлённый курс с деталями.

    Raises:
        ForbiddenError: Если актор не может изменять курс.
        ConflictError: Если новый slug уже занят.
        NotFoundError: Если новый владелец не найден.

    Notes:
        Публичность хранится флагом; для показа в публичном каталоге курс
        должен быть ещё и в статусе `published`.

    Examples:
        >>> detail = await update_course(session, actor, course, payload)
    """
    ensure_course_writer(actor, course)
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    translations: list[CourseTranslationInput] = payload.translations or []
    updates.pop("translations", None)
    slug_value: Any = updates.pop("slug", None)
    owner_value: Any = updates.pop("owner_id", None)

    if slug_value is not None:
        course.slug = await validate_course_update_slug(session, course, str(slug_value))

    if "owner_id" in payload.model_fields_set:
        if actor.role != UserRole.ADMIN.value:
            raise ForbiddenError()

        await validate_course_owner(session, owner_value)
        course.owner_id = owner_value

    apply_course_update_fields(course, payload, updates)

    if payload.translations is not None:
        await upsert_course_translations(session, course.id, translations)

    await session.commit()
    await session.refresh(course)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_UPDATED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=course.id,
        details={"changed_fields": sorted(payload.model_dump(exclude_unset=True).keys())},
    )

    if "is_public" in payload.model_fields_set or "status" in payload.model_fields_set:
        log_audit(
            AuditEvent.COURSE_VISIBILITY_CHANGED,
            actor_id=actor.id,
            entity_type="course",
            entity_id=course.id,
            details={"is_public": course.is_public, "status": course.status},
        )

    return await build_course_detail(session, course)


async def get_course_translations(session: AsyncSession, course_id: UUID) -> list[CourseTranslation]:
    """
    Возвращает переводы курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        list[CourseTranslation]: Переводы курса.

    Notes:
        Используется внутренними и публичными сервисами.

    Examples:
        >>> translations = await get_course_translations(session, course_id)
    """
    statement: Any = (
        select(CourseTranslation).where(CourseTranslation.course_id == course_id).order_by(CourseTranslation.locale)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_course_plan_items(session: AsyncSession, course_id: UUID) -> list[CoursePlanItem]:
    """
    Возвращает темы плана курса в строгом порядке позиций.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        list[CoursePlanItem]: Темы плана, отсортированные по `position`.

    Notes:
        Порядок позиций определяет порядок прохождения тем группой.

    Examples:
        >>> items = await get_course_plan_items(session, course_id)
    """
    statement: Any = (
        select(CoursePlanItem).where(CoursePlanItem.course_id == course_id).order_by(CoursePlanItem.position)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def create_plan_item(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
    payload: CoursePlanItemCreateRequest,
) -> CoursePlanItemResponse:
    """
    Добавляет тему в план курса с проверкой строгого порядка позиций.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, изменяющий план.
        course_id: UUID курса.
        payload: Данные новой темы.

    Returns:
        CoursePlanItemResponse: Созданная тема плана.

    Raises:
        ForbiddenError: Если актор не может изменять курс.
        UnprocessableError: Если позиция создаёт пропуск в плане.
        ConflictError: Если позиция уже занята.

    Notes:
        При отсутствии позиции тема добавляется в конец плана.

    Examples:
        >>> item = await create_plan_item(session, actor, course_id, payload)
    """
    course: Course = await get_course_or_404(session, course_id)
    ensure_course_writer(actor, course)
    items: list[CoursePlanItem] = await get_course_plan_items(session, course_id)
    count: int = len(items)

    if payload.position is None:
        position: int = count + 1
    else:
        if payload.position > count + 1:
            raise UnprocessableError("Позиция нарушает порядок плана.", code="plan_order_violation")

        if any(item.position == payload.position for item in items):
            raise ConflictError("Позиция темы плана уже занята.", code="plan_position_taken")

        position = payload.position

    item: CoursePlanItem = CoursePlanItem(
        course_id=course_id,
        position=position,
        title=payload.title.strip(),
        description=payload.description,
        planned_minutes=payload.planned_minutes,
        materials=list(payload.materials),
    )
    session.add(item)
    await session.commit()
    await session.refresh(item)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_PLAN_CHANGED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=course_id,
        details={"action": "item_created", "plan_item_id": str(item.id), "position": item.position},
    )

    return CoursePlanItemResponse.model_validate(item)


async def get_plan_item_or_404(session: AsyncSession, item_id: UUID) -> CoursePlanItem:
    """
    Возвращает тему плана по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        item_id: UUID темы плана.

    Returns:
        CoursePlanItem: Найденная тема плана.

    Raises:
        NotFoundError: Если тема плана не существует.

    Notes:
        Используется эндпоинтами изменения/удаления темы.

    Examples:
        >>> item = await get_plan_item_or_404(session, item_id)
    """
    statement: Any = select(CoursePlanItem).where(CoursePlanItem.id == item_id)
    result: Any = await session.execute(statement)
    item: CoursePlanItem | None = result.scalar_one_or_none()

    if item is None:
        raise NotFoundError()

    return item


async def update_plan_item(
    session: AsyncSession,
    actor: User,
    item_id: UUID,
    payload: CoursePlanItemUpdateRequest,
) -> CoursePlanItemResponse:
    """
    Обновляет тему плана курса, при необходимости перемещая её по позиции.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, изменяющий план.
        item_id: UUID темы плана.
        payload: Изменяемые поля темы.

    Returns:
        CoursePlanItemResponse: Обновлённая тема плана.

    Raises:
        ForbiddenError: Если актор не может изменять курс.
        UnprocessableError: Если новая позиция вне диапазона 1..N.

    Notes:
        Перемещение позиции сдвигает остальные темы, сохраняя непрерывный порядок.

    Examples:
        >>> item = await update_plan_item(session, actor, item_id, payload)
    """
    item: CoursePlanItem = await get_plan_item_or_404(session, item_id)
    course: Course = await get_course_or_404(session, item.course_id)
    ensure_course_writer(actor, course)
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    new_position: Any = updates.pop("position", None)

    if new_position is not None and new_position != item.position:
        await move_plan_item(session, item.course_id, item.id, int(new_position))

    for field_name in ("title", "description", "planned_minutes", "materials"):
        if field_name in updates:
            setattr(item, field_name, updates[field_name])

    await session.commit()
    await session.refresh(item)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_PLAN_CHANGED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=item.course_id,
        details={"action": "item_updated", "plan_item_id": str(item.id)},
    )

    return CoursePlanItemResponse.model_validate(item)


async def delete_plan_item(session: AsyncSession, actor: User, item_id: UUID) -> None:
    """
    Удаляет тему плана и перенумеровывает оставшиеся темы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, изменяющий план.
        item_id: UUID темы плана.

    Raises:
        ForbiddenError: Если актор не может изменять курс.

    Notes:
        После удаления позиции тем снова идут 1..N без пропусков.

    Examples:
        >>> await delete_plan_item(session, actor, item_id)
    """
    item: CoursePlanItem = await get_plan_item_or_404(session, item_id)
    course: Course = await get_course_or_404(session, item.course_id)
    ensure_course_writer(actor, course)
    course_id: UUID = item.course_id
    await session.delete(item)
    await session.flush()
    await renumber_course_plan_items(session, course_id)
    await session.commit()
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_PLAN_CHANGED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=course_id,
        details={"action": "item_deleted", "plan_item_id": str(item_id)},
    )


async def create_plan_version(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
) -> CoursePlanVersionResponse:
    """
    Создаёт новую версию плана курса со снимком текущих тем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, публикующий версию.
        course_id: UUID курса.

    Returns:
        CoursePlanVersionResponse: Созданная версия плана.

    Raises:
        ForbiddenError: Если актор не может изменять курс.

    Notes:
        Активные группы не переключаются на новую версию автоматически.

    Examples:
        >>> version = await create_plan_version(session, actor, course_id)
    """
    course: Course = await get_course_or_404(session, course_id)
    ensure_course_writer(actor, course)
    items: list[CoursePlanItem] = await get_course_plan_items(session, course_id)
    version_stmt: Any = select(func.coalesce(func.max(CoursePlanVersion.version), 0)).where(
        CoursePlanVersion.course_id == course_id
    )
    version_result: Any = await session.execute(version_stmt)
    next_version: int = int(version_result.scalar_one()) + 1
    snapshot: list[dict[str, Any]] = [
        {
            "id": str(item.id),
            "position": item.position,
            "title": item.title,
            "description": item.description,
            "planned_minutes": item.planned_minutes,
            "materials": item.materials,
        }
        for item in items
    ]
    version: CoursePlanVersion = CoursePlanVersion(
        course_id=course_id,
        version=next_version,
        snapshot=snapshot,
        published_by=actor.id,
    )
    session.add(version)
    await session.commit()
    await session.refresh(version)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.COURSE_PLAN_CHANGED,
        actor_id=actor.id,
        entity_type="course",
        entity_id=course_id,
        details={"action": "version_published", "version_id": str(version.id), "version": version.version},
    )

    return CoursePlanVersionResponse.model_validate(version)


async def get_latest_plan_version_number(session: AsyncSession, course_id: UUID) -> int | None:
    """
    Возвращает номер последней опубликованной версии плана курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        int | None: Номер последней версии или `None`, если версий ещё нет.

    Notes:
        Используется при переводе группы в статус `active` для фиксации `plan_version`.

    Examples:
        >>> version = await get_latest_plan_version_number(session, course_id)
    """
    statement: Any = select(func.max(CoursePlanVersion.version)).where(CoursePlanVersion.course_id == course_id)
    result: Any = await session.execute(statement)
    value: int | None = result.scalar_one_or_none()

    return int(value) if value is not None else None


async def list_subscription_plans(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
) -> list[SubscriptionPlan]:
    """
    Возвращает тарифы курса в видимых актору филиалах.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, запрашивающий тарифы.
        course_id: UUID курса.

    Returns:
        list[SubscriptionPlan]: Тарифы курса.

    Raises:
        NotFoundError: Если курс не найден.

    Notes:
        Фильтрация по филиалам выполняется через `resolve_visible_branches`.

    Examples:
        >>> plans = await list_subscription_plans(session, actor, course_id)
    """
    await get_course_or_404(session, course_id)
    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.visible:
        return []

    statement: Any = (
        select(SubscriptionPlan)
        .where(SubscriptionPlan.course_id == course_id, SubscriptionPlan.branch_id.in_(scope.visible))
        .order_by(SubscriptionPlan.created_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def create_subscription_plan(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
    payload: SubscriptionPlanCreateRequest,
) -> SubscriptionPlan:
    """
    Создаёт тариф курса для филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала.
        course_id: UUID курса.
        payload: Параметры тарифа и филиал.

    Returns:
        SubscriptionPlan: Созданный тариф.

    Raises:
        NotFoundError: Если курс или филиал не найдены/не видимы.
        ForbiddenError: Если нет уровня `manage` в филиале.
        ConflictError: Если филиал закрыт (код `branch_closed`).

    Notes:
        Валюта тарифа берётся из филиала.

    Examples:
        >>> plan = await create_subscription_plan(session, actor, course_id, payload)
    """
    await get_course_or_404(session, course_id)
    branch = await get_manageable_branch(session, actor, payload.branch_id)
    ensure_branch_open(branch)
    plan: SubscriptionPlan = SubscriptionPlan(
        course_id=course_id,
        branch_id=branch.id,
        lessons_count=payload.lessons_count,
        price_minor=payload.price_minor,
        currency=branch.currency,
        is_active=payload.is_active,
        valid_from=payload.valid_from,
        valid_to=payload.valid_to,
    )
    session.add(plan)
    await session.commit()
    await session.refresh(plan)
    await invalidate_public_catalog_cache()

    return plan


__all__ = [
    "build_course_detail",
    "create_course",
    "create_plan_item",
    "create_plan_version",
    "create_subscription_plan",
    "delete_plan_item",
    "ensure_course_writer",
    "get_course_or_404",
    "get_course_plan_items",
    "get_course_translations",
    "get_latest_plan_version_number",
    "get_plan_item_or_404",
    "list_courses",
    "list_subscription_plans",
    "update_course",
    "update_plan_item",
    "upsert_course_translations",
]
