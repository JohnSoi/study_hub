"""
Сервисы модуля organization: филиалы, доступы сотрудников, закрытие и feature-флаги.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditActorType,
    AuditEvent,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
)
from app.modules.identity import User, get_user_by_id, list_users
from app.modules.notifications import add_outbox_event

from .consts import BRANCH_CLOSING_BLOCKED_EVENT_TYPE, BRANCH_MANAGEMENT_ROLES, STAFF_ROLES
from .models import Branch, BranchFeature, StaffBranchAccess
from .schemas import (
    BranchActiveResources,
    BranchCloseRequest,
    BranchCreateRequest,
    BranchFeatureResponse,
    BranchResourceGroup,
    BranchResourceTeacher,
    BranchUpdateRequest,
    StaffAccessCreateRequest,
    StaffAccessResponse,
    StaffAccessUpdateRequest,
    VisibleBranches,
)
from .types import StaffAccessLevel
from .utils import (
    build_staff_access_response,
    normalize_currency,
    prepare_branch_updates,
    validate_branch_city,
    validate_feature_key,
    validate_timezone,
)


async def resolve_visible_branches(session: AsyncSession, user: User) -> VisibleBranches:
    """
    Вычисляет филиалы, видимые и управляемые пользователем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Аутентифицированный пользователь.

    Returns:
        VisibleBranches: Множества видимых и управляемых UUID филиалов.

    Notes:
        Администратор с `has_all_branches=True` видит и управляет всеми филиалами.
        Остальные пользователи получают доступ через `staff_branch_access`
        (`view` — только видит, `manage` — видит и управляет).

    Examples:
        >>> scope = await resolve_visible_branches(session, user)
    """

    if user.role == UserRole.ADMIN.value and user.has_all_branches:
        branch_result: Any = await session.execute(select(Branch.id))
        all_ids: frozenset[UUID] = frozenset(branch_result.scalars().all())

        return VisibleBranches(visible=all_ids, manageable=all_ids)

    access_stmt: Any = select(StaffBranchAccess.branch_id, StaffBranchAccess.access_level).where(
        StaffBranchAccess.user_id == user.id
    )
    access_result: Any = await session.execute(access_stmt)
    rows: list[tuple[UUID, str]] = [(row[0], row[1]) for row in access_result.all()]
    visible_ids: frozenset[UUID] = frozenset(branch_id for branch_id, _level in rows)
    manageable_ids: frozenset[UUID] = frozenset(
        branch_id for branch_id, level in rows if level == StaffAccessLevel.MANAGE.value
    )

    return VisibleBranches(visible=visible_ids, manageable=manageable_ids)


async def list_visible_branches(session: AsyncSession, user: User) -> list[Branch]:
    """
    Возвращает филиалы, видимые пользователю, в алфавитном порядке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Аутентифицированный пользователь.

    Returns:
        list[Branch]: Видимые филиалы.

    Notes:
        Список фильтруется через `resolve_visible_branches`.

    Examples:
        >>> branches = await list_visible_branches(session, user)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, user)

    if not scope.visible:
        return []

    statement: Any = select(Branch).where(Branch.id.in_(scope.visible)).order_by(Branch.name)
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_visible_branch(session: AsyncSession, user: User, branch_id: UUID) -> Branch:
    """
    Возвращает филиал, если он видим пользователю, иначе выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Аутентифицированный пользователь.
        branch_id: UUID филиала.

    Returns:
        Branch: Найденный видимый филиал.

    Raises:
        NotFoundError: Если филиал не существует или не входит в видимую область.

    Notes:
        Чужой и несуществующий филиал неразличимы для клиента.

    Examples:
        >>> branch = await get_visible_branch(session, user, branch_id)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, user)

    if branch_id not in scope.visible:
        raise NotFoundError()

    statement: Any = select(Branch).where(Branch.id == branch_id)
    result: Any = await session.execute(statement)
    branch: Branch | None = result.scalar_one_or_none()

    if branch is None:
        raise NotFoundError()

    return branch


async def get_manageable_branch(session: AsyncSession, user: User, branch_id: UUID) -> Branch:
    """
    Возвращает филиал для изменения, проверяя видимость и уровень `manage`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Аутентифицированный пользователь.
        branch_id: UUID филиала.

    Returns:
        Branch: Филиал с доступом на изменение.

    Raises:
        NotFoundError: Если филиал не существует или не видим пользователю.
        ForbiddenError: Если у пользователя нет уровня `manage` в филиале.

    Notes:
        Чужой филиал скрывается за `404`; недостаток уровня доступа — `403`.

    Examples:
        >>> branch = await get_manageable_branch(session, user, branch_id)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, user)
    branch: Branch = await get_visible_branch(session, user, branch_id)

    if branch_id not in scope.manageable:
        raise ForbiddenError()

    return branch


async def list_public_branches(session: AsyncSession) -> list[Branch]:
    """
    Возвращает публичные открытые филиалы для публичного каталога.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[Branch]: Филиалы с `is_public=True` и ненаступившим `closes_at`.

    Notes:
        Закрытые или непубличные филиалы в выдачу не попадают.

    Examples:
        >>> branches = await list_public_branches(session)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(Branch)
        .where(
            Branch.is_public.is_(True),
            or_(Branch.closes_at.is_(None), Branch.closes_at > now),
        )
        .order_by(Branch.name)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def get_branch_by_id(session: AsyncSession, branch_id: UUID) -> Branch | None:
    """
    Возвращает филиал по UUID без проверки прав.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        Branch | None: Найденный филиал или `None`.

    Notes:
        Используется внутренними сервисами (например, публичными заявками)
        для различения отсутствующего и закрытого филиала.

    Examples:
        >>> branch = await get_branch_by_id(session, branch_id)
    """
    statement: Any = select(Branch).where(Branch.id == branch_id)
    result: Any = await session.execute(statement)

    return cast(Branch | None, result.scalar_one_or_none())


async def get_public_branch_by_id(session: AsyncSession, branch_id: UUID) -> Branch | None:
    """
    Возвращает публичный открытый филиал по UUID или `None`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        Branch | None: Публичный открытый филиал или `None`.

    Notes:
        Используется публичными эндпоинтами и проверками ссылок лидов.

    Examples:
        >>> branch = await get_public_branch_by_id(session, branch_id)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = select(Branch).where(
        Branch.id == branch_id,
        Branch.is_public.is_(True),
        or_(Branch.closes_at.is_(None), Branch.closes_at > now),
    )
    result: Any = await session.execute(statement)

    return cast(Branch | None, result.scalar_one_or_none())


async def create_branch(session: AsyncSession, payload: BranchCreateRequest) -> Branch:
    """
    Создаёт новый филиал.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payload: Данные нового филиала.

    Returns:
        Branch: Созданный филиал.

    Raises:
        UnprocessableError: Если название пустое, неверный часовой пояс/валюта
            или для офлайн-филиала не указан город.

    Notes:
        Создание филиала доступно только администратору (проверяется в API).

    Examples:
        >>> branch = await create_branch(session, payload)
    """
    name: str = payload.name.strip()

    if not name:
        raise UnprocessableError("Название филиала не может быть пустым.", code="invalid_branch_name")

    city: str | None = payload.city.strip() if payload.city is not None else None
    validate_branch_city(payload.is_online, city)
    timezone_name: str = validate_timezone(payload.timezone)
    currency: str = normalize_currency(payload.currency)
    branch: Branch = Branch(
        name=name,
        city=city,
        address=payload.address.strip() if payload.address is not None else None,
        phone=payload.phone.strip() if payload.phone is not None else None,
        email=str(payload.email).lower() if payload.email is not None else None,
        timezone=timezone_name,
        currency=currency,
        is_online=payload.is_online,
        is_public=payload.is_public,
    )
    session.add(branch)
    await session.commit()
    await session.refresh(branch)
    await invalidate_public_catalog_cache()

    return branch


async def update_branch(session: AsyncSession, branch: Branch, payload: BranchUpdateRequest) -> Branch:
    """
    Обновляет разрешённые поля филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: Изменяемый филиал.
        payload: Частично заполненные новые поля.

    Returns:
        Branch: Обновлённый филиал.

    Raises:
        ConflictError: При попытке сделать закрытый филиал публичным.
        UnprocessableError: При некорректных значениях полей.

    Notes:
        `closes_at` через этот метод не изменяется; используются `close`/`reopen`.

    Examples:
        >>> branch = await update_branch(session, branch, BranchUpdateRequest(is_public=True))
    """
    prepared: dict[str, Any] = prepare_branch_updates(branch, payload)

    for field_name, value in prepared.items():
        setattr(branch, field_name, value)

    await session.commit()
    await session.refresh(branch)
    await invalidate_public_catalog_cache()

    return branch


async def get_branch_active_resources(session: AsyncSession, branch_id: UUID) -> BranchActiveResources:
    """
    Возвращает активные группы и назначения преподавателей филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        BranchActiveResources: Активные ресурсы, блокирующие закрытие.

    Notes:
        Чтение групп и преподавателей выполняется через публичные сервисы
        модуля groups, без прямого импорта его внутренних моделей.

    Examples:
        >>> resources = await get_branch_active_resources(session, branch_id)
    """
    from app.modules.groups import get_active_group_refs, get_active_teacher_refs

    group_refs = await get_active_group_refs(session, branch_id)
    teacher_refs = await get_active_teacher_refs(session, branch_id)
    groups: list[BranchResourceGroup] = [
        BranchResourceGroup(id=group.id, title=group.title, status=group.status.value) for group in group_refs
    ]
    teachers: list[BranchResourceTeacher] = [
        BranchResourceTeacher(id=teacher.id, group_id=teacher.group_id, teacher_id=teacher.teacher_id)
        for teacher in teacher_refs
    ]
    resources: BranchActiveResources = BranchActiveResources(groups=groups, teachers=teachers)

    return resources


async def ensure_branch_has_no_active_resources(session: AsyncSession, branch_id: UUID) -> None:
    """
    Проверяет отсутствие активных ресурсов и выбрасывает `409` при их наличии.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Raises:
        ConflictError: С кодом `branch_has_active_resources` и списками
            групп и преподавателей в деталях.

    Notes:
        Используется при установке `closes_at` и повторной проверке в момент
        наступления даты закрытия.

    Examples:
        >>> await ensure_branch_has_no_active_resources(session, branch_id)
    """
    resources: BranchActiveResources = await get_branch_active_resources(session, branch_id)

    if not resources.is_empty():
        details: dict[str, Any] = {
            "groups": [group.model_dump(mode="json") for group in resources.groups],
            "teachers": [teacher.model_dump(mode="json") for teacher in resources.teachers],
        }
        raise ConflictError(
            "В филиале есть активные группы или преподаватели.",
            code="branch_has_active_resources",
            details=details,
        )


async def close_branch(session: AsyncSession, branch: Branch, payload: BranchCloseRequest) -> Branch:
    """
    Устанавливает дату закрытия филиала после проверки активных ресурсов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: Закрываемый филиал.
        payload: Дата и время закрытия в UTC.

    Returns:
        Branch: Обновлённый филиал с `closes_at`.

    Raises:
        ConflictError: Если в филиале есть активные группы или преподаватели.

    Notes:
        Проверка выполняется всегда, даже для будущей даты закрытия.

    Examples:
        >>> branch = await close_branch(session, branch, BranchCloseRequest(closes_at=datetime.now(UTC)))
    """
    await ensure_branch_has_no_active_resources(session, branch.id)
    branch.closes_at = payload.closes_at
    await session.commit()
    await session.refresh(branch)
    await invalidate_public_catalog_cache()

    return branch


async def reopen_branch(session: AsyncSession, branch: Branch) -> Branch:
    """
    Открывает филиал, сбрасывая дату закрытия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: Открываемый филиал.

    Returns:
        Branch: Обновлённый филиал с `closes_at = None`.

    Notes:
        Доступно администратору и директору филиала (проверяется в API).

    Examples:
        >>> branch = await reopen_branch(session, branch)
    """
    branch.closes_at = None
    await session.commit()
    await session.refresh(branch)
    await invalidate_public_catalog_cache()

    return branch


async def list_branch_features(session: AsyncSession, branch_id: UUID) -> list[BranchFeatureResponse]:
    """
    Возвращает feature-флаги филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        list[BranchFeatureResponse]: Флаги, упорядоченные по ключу.

    Notes:
        Отсутствующие в БД флаги считаются выключенными на уровне сервисов.

    Examples:
        >>> features = await list_branch_features(session, branch_id)
    """
    statement: Any = (
        select(BranchFeature).where(BranchFeature.branch_id == branch_id).order_by(BranchFeature.feature_key)
    )
    result: Any = await session.execute(statement)
    features: list[BranchFeature] = list(result.scalars().all())
    responses: list[BranchFeatureResponse] = [
        BranchFeatureResponse(feature_key=feature.feature_key, enabled=feature.enabled) for feature in features
    ]

    return responses


async def set_branch_feature(
    session: AsyncSession,
    branch: Branch,
    feature_key: str,
    enabled: bool,
) -> BranchFeatureResponse:
    """
    Включает или выключает feature-флаг филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch: Филиал.
        feature_key: Ключ флага.
        enabled: Новое состояние.

    Returns:
        BranchFeatureResponse: Сохранённое состояние флага.

    Raises:
        UnprocessableError: Если ключ флага не соответствует шаблону.

    Notes:
        Создаёт запись флага, если её ещё не было.

    Examples:
        >>> feature = await set_branch_feature(session, branch, "telegram_enabled", True)
    """
    cleaned_key: str = validate_feature_key(feature_key)
    statement: Any = select(BranchFeature).where(
        BranchFeature.branch_id == branch.id,
        BranchFeature.feature_key == cleaned_key,
    )
    result: Any = await session.execute(statement)
    feature: BranchFeature | None = result.scalar_one_or_none()

    if feature is None:
        feature = BranchFeature(branch_id=branch.id, feature_key=cleaned_key, enabled=enabled)
        session.add(feature)
    else:
        feature.enabled = enabled

    await session.commit()
    await session.refresh(feature)
    await invalidate_public_catalog_cache()

    return BranchFeatureResponse(feature_key=feature.feature_key, enabled=feature.enabled)


async def ensure_branch_manager_role(actor: User) -> None:
    """
    Проверяет, что пользователь может управлять сотрудниками филиалов.

    Args:
        actor: Пользователь, выполняющий операцию.

    Raises:
        ForbiddenError: Если роль не входит в `BRANCH_MANAGEMENT_ROLES`.

    Notes:
        Управлять сотрудниками могут только администратор и директор.

    Examples:
        >>> await ensure_branch_manager_role(user)
    """
    allowed_roles: frozenset[str] = frozenset(role.value for role in BRANCH_MANAGEMENT_ROLES)

    if actor.role not in allowed_roles:
        raise ForbiddenError()


async def list_branch_staff(session: AsyncSession, branch_id: UUID) -> list[StaffAccessResponse]:
    """
    Возвращает список сотрудников филиала с их уровнями доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        list[StaffAccessResponse]: Назначения сотрудников филиала.

    Notes:
        Права доступа к филиалу проверяет API перед вызовом сервиса.

    Examples:
        >>> staff = await list_branch_staff(session, branch_id)
    """
    statement: Any = (
        select(StaffBranchAccess).where(StaffBranchAccess.branch_id == branch_id).order_by(StaffBranchAccess.created_at)
    )
    result: Any = await session.execute(statement)
    accesses: list[StaffBranchAccess] = list(result.scalars().all())
    user_ids: frozenset[UUID] = frozenset(access.user_id for access in accesses)

    if not user_ids:
        return []

    user_result: tuple[list[User], int] = await list_users(
        session,
        user_ids=user_ids,
        limit=max(len(user_ids), 1),
    )
    users: list[User] = user_result[0]
    users_by_id: dict[UUID, User] = {user.id: user for user in users}
    responses: list[StaffAccessResponse] = []

    for access in accesses:
        user: User | None = users_by_id.get(access.user_id)

        if user is not None:
            responses.append(build_staff_access_response(access, user))

    return responses


async def assign_staff_access(
    session: AsyncSession,
    actor: User,
    branch: Branch,
    payload: StaffAccessCreateRequest,
) -> StaffAccessResponse:
    """
    Назначает существующего сотрудника в филиал с уровнем доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, выполняющий назначение.
        branch: Филиал назначения.
        payload: Сотрудник, уровень доступа и признак удалённой работы.

    Returns:
        StaffAccessResponse: Созданное назначение.

    Raises:
        ForbiddenError: Если роль актора не позволяет управлять сотрудниками
            или директор пытается назначить администратора.
        NotFoundError: Если сотрудник не найден.
        UnprocessableError: Если пользователь не является сотрудником.
        ConflictError: Если сотрудник уже назначен в этот филиал.

    Notes:
        Уникальность пары `(user_id, branch_id)` обеспечивается БД и проверкой.

    Examples:
        >>> access = await assign_staff_access(session, actor, branch, payload)
    """
    await ensure_branch_manager_role(actor)
    target_user: User | None = await get_user_by_id(session, payload.user_id)

    if target_user is None:
        raise NotFoundError()

    if actor.role == UserRole.DIRECTOR.value and target_user.role == UserRole.ADMIN.value:
        raise ForbiddenError("Директор не может управлять администратором.")

    staff_role_values: frozenset[str] = frozenset(role.value for role in STAFF_ROLES)

    if target_user.role not in staff_role_values:
        raise UnprocessableError("Назначать в филиал можно только сотрудников.", code="user_not_staff")

    existing_stmt: Any = select(StaffBranchAccess).where(
        StaffBranchAccess.branch_id == branch.id,
        StaffBranchAccess.user_id == target_user.id,
    )
    existing_result: Any = await session.execute(existing_stmt)
    existing: StaffBranchAccess | None = existing_result.scalar_one_or_none()

    if existing is not None:
        raise ConflictError("Сотрудник уже назначен в этот филиал.", code="staff_already_assigned")

    access: StaffBranchAccess = StaffBranchAccess(
        branch_id=branch.id,
        user_id=target_user.id,
        access_level=payload.access_level.value,
        is_remote=payload.is_remote,
    )
    session.add(access)
    await session.commit()
    await session.refresh(access)
    log_audit(
        AuditEvent.STAFF_CREATED,
        actor_id=actor.id,
        branch_id=branch.id,
        entity_type="staff_access",
        entity_id=access.id,
        details={"user_id": str(target_user.id), "role": target_user.role, "access_level": access.access_level},
    )

    return build_staff_access_response(access, target_user)


async def update_staff_access(
    session: AsyncSession,
    actor: User,
    access_id: UUID,
    payload: StaffAccessUpdateRequest,
) -> StaffAccessResponse:
    """
    Изменяет уровень доступа или признак удалённой работы сотрудника.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, выполняющий изменение.
        access_id: UUID записи `staff_branch_access`.
        payload: Новые значения доступа.

    Returns:
        StaffAccessResponse: Обновлённое назначение.

    Raises:
        NotFoundError: Если назначение или филиал не входят в видимую область.
        ForbiddenError: Если нет прав управления или директор меняет администратора.

    Notes:
        Чужой филиал скрывается за `404`, недостаток уровня `manage` — за `403`.

    Examples:
        >>> access = await update_staff_access(session, actor, access_id, payload)
    """
    await ensure_branch_manager_role(actor)
    access_stmt: Any = select(StaffBranchAccess).where(StaffBranchAccess.id == access_id)
    access_result: Any = await session.execute(access_stmt)
    access: StaffBranchAccess | None = access_result.scalar_one_or_none()

    if access is None:
        raise NotFoundError()

    await get_manageable_branch(session, actor, access.branch_id)
    target_user: User | None = await get_user_by_id(session, access.user_id)

    if target_user is None:
        raise NotFoundError()

    if actor.role == UserRole.DIRECTOR.value and target_user.role == UserRole.ADMIN.value:
        raise ForbiddenError("Директор не может управлять администратором.")

    if payload.access_level is not None:
        access.access_level = payload.access_level.value

    if payload.is_remote is not None:
        access.is_remote = payload.is_remote

    await session.commit()
    await session.refresh(access)
    log_audit(
        AuditEvent.STAFF_ACCESS_CHANGED,
        actor_id=actor.id,
        branch_id=access.branch_id,
        entity_type="staff_access",
        entity_id=access.id,
        details={
            "user_id": str(access.user_id),
            "access_level": access.access_level,
            "is_remote": access.is_remote,
            "changed_fields": sorted(payload.model_dump(exclude_unset=True).keys()),
        },
    )

    return build_staff_access_response(access, target_user)


async def process_due_branch_closures(session: AsyncSession) -> int:
    """
    Обрабатывает наступившие даты закрытия филиалов.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        int: Количество обработанных филиалов с наступившей датой закрытия.

    Notes:
        Для филиалов с активными группами/преподавателями закрытие не применяется:
        `closes_at` сбрасывается в `NULL`, в outbox пишется событие
        `branch.closing_blocked` (payload без PII). Филиалы без активных ресурсов
        остаются закрытыми (`closes_at` в прошлом).

    Examples:
        >>> processed = await process_due_branch_closures(session)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = select(Branch).where(Branch.closes_at.is_not(None), Branch.closes_at <= now)
    result: Any = await session.execute(statement)
    branches: list[Branch] = list(result.scalars().all())
    processed: int = 0

    for branch in branches:
        resources: BranchActiveResources = await get_branch_active_resources(session, branch.id)

        if not resources.is_empty():
            branch.closes_at = None
            await add_outbox_event(
                session,
                event_type=BRANCH_CLOSING_BLOCKED_EVENT_TYPE,
                payload={
                    "branch_id": str(branch.id),
                    "groups_count": len(resources.groups),
                    "teachers_count": len(resources.teachers),
                },
            )
            log_audit(
                AuditEvent.BRANCH_CLOSURE_BLOCKED,
                actor_type=AuditActorType.SYSTEM,
                branch_id=branch.id,
                entity_type="branch",
                entity_id=branch.id,
                details={
                    "groups_count": len(resources.groups),
                    "teachers_count": len(resources.teachers),
                },
            )

        processed += 1

    if branches:
        await session.commit()

    return processed


__all__ = [
    "assign_staff_access",
    "close_branch",
    "create_branch",
    "ensure_branch_has_no_active_resources",
    "ensure_branch_manager_role",
    "get_branch_active_resources",
    "get_branch_by_id",
    "get_manageable_branch",
    "get_public_branch_by_id",
    "get_visible_branch",
    "list_branch_features",
    "list_branch_staff",
    "list_public_branches",
    "list_visible_branches",
    "process_due_branch_closures",
    "reopen_branch",
    "resolve_visible_branches",
    "set_branch_feature",
    "update_branch",
    "update_staff_access",
]
