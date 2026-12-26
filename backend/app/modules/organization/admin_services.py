"""
Сервисы администрирования пользователей модуля organization.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditEvent, ConflictError, ForbiddenError, NotFoundError, UnprocessableError, UserRole, log_audit
from app.modules.identity import (
    DeviceResponse,
    User,
    UserDevice,
    anonymize_user_account,
    anonymize_user_devices,
    count_active_admins,
    create_user_account,
    get_user_by_id,
    list_user_devices,
    list_users,
    revoke_all_user_sessions,
    update_user_account,
)

from .consts import BRANCH_MANAGEMENT_ROLES, DIRECTOR_CREATABLE_ROLES
from .models import Branch, StaffBranchAccess
from .schemas import (
    AdminUserCreateRequest,
    AdminUserExportResponse,
    AdminUserListResponse,
    AdminUserResponse,
    AdminUserUpdateRequest,
    StaffAccessCreateRequest,
    StaffAccessResponse,
    VisibleBranches,
)
from .services import assign_staff_access, get_manageable_branch, get_visible_branch, resolve_visible_branches
from .utils import build_staff_access_response


async def ensure_user_admin_role(actor: User) -> None:
    """
    Проверяет право пользователя управлять пользователями системы.

    Args:
        actor: Пользователь, выполняющий операцию.

    Raises:
        ForbiddenError: Если роль актора не `admin` и не `director`.

    Notes:
        Администратор управляет всеми пользователями; директор — только
        сотрудниками своих управляемых филиалов без роли `admin`.

    Examples:
        >>> await ensure_user_admin_role(actor)
    """
    allowed_roles: frozenset[str] = frozenset(role.value for role in BRANCH_MANAGEMENT_ROLES)

    if actor.role not in allowed_roles:
        raise ForbiddenError()


async def ensure_user_manageable(session: AsyncSession, actor: User, target: User) -> None:
    """
    Проверяет, может ли актор управлять целевым пользователем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, выполняющий операцию.
        target: Изменяемый пользователь.

    Raises:
        ForbiddenError: Если директор пытается управлять администратором.
        NotFoundError: Если целевой пользователь не привязан к управляемым
            филиалам директора.

    Notes:
        Администратор может управлять любым пользователем. Чужой для директора
        пользователь скрывается за `404`.

    Examples:
        >>> await ensure_user_manageable(session, actor, target)
    """

    if actor.role == UserRole.ADMIN.value:
        return

    if actor.role != UserRole.DIRECTOR.value:
        raise ForbiddenError()

    if target.role == UserRole.ADMIN.value:
        raise ForbiddenError("Директор не может управлять администратором.")

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.manageable:
        raise NotFoundError()

    statement: Any = (
        select(StaffBranchAccess.id)
        .where(
            StaffBranchAccess.user_id == target.id,
            StaffBranchAccess.branch_id.in_(scope.manageable),
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    if result.scalar_one_or_none() is None:
        raise NotFoundError()


async def resolve_user_creation_branch(
    session: AsyncSession,
    actor: User,
    requested_branch_id: UUID | None,
) -> Branch | None:
    """
    Определяет филиал для назначения создаваемого пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, создающий учётную запись.
        requested_branch_id: UUID филиала из запроса или `None`.

    Returns:
        Branch | None: Филиал для назначения доступа или `None` для администратора
        без явного филиала.

    Raises:
        NotFoundError: Если запрошенный филиал не видим актору.
        ForbiddenError: Если нет прав управления филиалом или у директора
            нет управляемых филиалов.
        UnprocessableError: Если директор имеет несколько филиалов и не указал `branch_id`.

    Notes:
        Директор с единственным управляемым филиалом может не передавать `branch_id`.

    Examples:
        >>> branch = await resolve_user_creation_branch(session, actor, None)
    """

    if requested_branch_id is not None:
        return await get_manageable_branch(session, actor, requested_branch_id)

    if actor.role == UserRole.ADMIN.value:
        return None

    if actor.role != UserRole.DIRECTOR.value:
        raise ForbiddenError()

    scope: VisibleBranches = await resolve_visible_branches(session, actor)

    if not scope.manageable:
        raise ForbiddenError()

    if len(scope.manageable) > 1:
        raise UnprocessableError(
            "Укажите branch_id: директор управляет несколькими филиалами.",
            code="branch_required",
        )

    branch_id: UUID = next(iter(scope.manageable))

    return await get_visible_branch(session, actor, branch_id)


async def resolve_admin_user_filters(
    session: AsyncSession,
    actor: User,
    branch_id: UUID | None,
) -> tuple[frozenset[UUID] | None, frozenset[str] | None]:
    """
    Определяет фильтры списка пользователей по правам актора и филиалу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: Необязательный UUID филиала.

    Returns:
        tuple[frozenset[UUID] | None, frozenset[str] | None]: Множество UUID
        пользователей для выборки (`None` — без ограничения) и множество
        исключаемых ролей.

    Raises:
        NotFoundError: Если указанный филиал не видим актору.
        ForbiddenError: Если нет уровня `manage` в указанном филиале.

    Notes:
        Директор ограничивается сотрудниками своих управляемых филиалов
        и не видит администраторов.

    Examples:
        >>> user_ids, excluded = await resolve_admin_user_filters(session, actor, None)
    """
    scope: VisibleBranches = await resolve_visible_branches(session, actor)
    exclude_roles: frozenset[str] | None = (
        frozenset({UserRole.ADMIN.value}) if actor.role != UserRole.ADMIN.value else None
    )

    if branch_id is not None:
        if branch_id not in scope.visible:
            raise NotFoundError()

        if branch_id not in scope.manageable:
            raise ForbiddenError()

        branch_stmt: Any = select(StaffBranchAccess.user_id).where(StaffBranchAccess.branch_id == branch_id)
        branch_result: Any = await session.execute(branch_stmt)

        return frozenset(branch_result.scalars().all()), exclude_roles

    if actor.role == UserRole.ADMIN.value:
        return None, None

    branch_ids: frozenset[UUID] = scope.manageable

    if not branch_ids:
        return frozenset(), exclude_roles

    director_stmt: Any = select(StaffBranchAccess.user_id).where(StaffBranchAccess.branch_id.in_(branch_ids))
    director_result: Any = await session.execute(director_stmt)

    return frozenset(director_result.scalars().all()), exclude_roles


async def list_admin_users(
    session: AsyncSession,
    actor: User,
    *,
    branch_id: UUID | None,
    search: str | None,
    page: int,
    page_size: int,
) -> AdminUserListResponse:
    """
    Возвращает пользователей в пределах прав актора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: Необязательный фильтр по филиалу.
        search: Необязательная подстрока поиска по email или ФИО.
        page: Номер страницы (с 1).
        page_size: Размер страницы (1–100).

    Returns:
        AdminUserListResponse: Страница пользователей и общее число записей.

    Raises:
        ForbiddenError: При недостатке прав роли или уровня доступа.
        NotFoundError: Если указанный филиал не видим актору.
        UnprocessableError: При некорректной пагинации.

    Notes:
        Директор видит только сотрудников своих управляемых филиалов
        и не видит пользователей с ролью `admin`.

    Examples:
        >>> response = await list_admin_users(session, actor, branch_id=None, search=None, page=1, page_size=20)
    """
    await ensure_user_admin_role(actor)

    if page < 1 or not 1 <= page_size <= 100:
        raise UnprocessableError("Некорректные параметры пагинации.", code="invalid_query")

    user_ids, exclude_roles = await resolve_admin_user_filters(session, actor, branch_id)

    if user_ids is not None and not user_ids:
        return AdminUserListResponse(items=[], total=0, page=page, page_size=page_size)

    offset: int = (page - 1) * page_size
    user_result: tuple[list[User], int] = await list_users(
        session,
        user_ids=user_ids,
        search=search,
        exclude_roles=exclude_roles,
        limit=page_size,
        offset=offset,
    )
    users: list[User] = user_result[0]
    total: int = user_result[1]
    items: list[AdminUserResponse] = [AdminUserResponse.model_validate(user) for user in users]

    return AdminUserListResponse(items=items, total=total, page=page, page_size=page_size)


async def create_admin_user(
    session: AsyncSession,
    actor: User,
    payload: AdminUserCreateRequest,
) -> AdminUserResponse:
    """
    Создаёт пользователя от имени администратора или директора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, создающий учётную запись.
        payload: Данные нового пользователя и опциональное назначение в филиал.

    Returns:
        AdminUserResponse: Созданный пользователь.

    Raises:
        ForbiddenError: Если директор пытается создать администратора или
            пользователя вне разрешённых сотруднических ролей.
        NotFoundError: Если филиал не входит в видимую область.
        ConflictError: Если email уже занят.

    Notes:
        Администратор может создавать пользователей с любой ролью; при роли `admin`
        выставляется `has_all_branches=True`. Директор создаёт только сотрудников
        своих управляемых филиалов без роли `admin`.

    Example:
        >>> user = await create_admin_user(session, actor, payload)
    """
    await ensure_user_admin_role(actor)

    if actor.role == UserRole.DIRECTOR.value and (
        payload.role == UserRole.ADMIN or payload.role not in DIRECTOR_CREATABLE_ROLES
    ):
        raise ForbiddenError("Директор может создавать только сотрудников филиала без роли администратора.")

    branch: Branch | None = await resolve_user_creation_branch(session, actor, payload.branch_id)
    user: User = await create_user_account(
        session,
        email=str(payload.email),
        password=payload.password,
        full_name=payload.full_name,
        role=payload.role,
        has_all_branches=payload.role == UserRole.ADMIN,
    )

    if branch is not None:
        await assign_staff_access(
            session,
            actor,
            branch,
            StaffAccessCreateRequest(
                user_id=user.id,
                access_level=payload.access_level,
                is_remote=payload.is_remote,
            ),
        )

    log_audit(
        AuditEvent.ADMIN_USER_CREATED,
        actor_id=actor.id,
        branch_id=branch.id if branch is not None else None,
        entity_type="user",
        entity_id=user.id,
        details={"role": user.role, "branch_assigned": branch is not None},
    )

    return AdminUserResponse.model_validate(user)


async def ensure_role_update_allowed(actor: User, payload: AdminUserUpdateRequest) -> None:
    """
    Проверяет право актора назначать новую роль пользователю.

    Args:
        actor: Администратор или директор.
        payload: Изменяемые поля пользователя.

    Raises:
        ForbiddenError: Если директор назначает роль администратора или
            роль вне разрешённого набора сотрудников.

    Notes:
        Администратор может назначать любую роль.

    Examples:
        >>> await ensure_role_update_allowed(actor, payload)
    """

    if actor.role != UserRole.DIRECTOR.value or payload.role is None:
        return

    if payload.role == UserRole.ADMIN or payload.role not in DIRECTOR_CREATABLE_ROLES:
        raise ForbiddenError("Директор не может назначать эту роль.")


async def ensure_not_last_admin(
    session: AsyncSession,
    target: User,
    payload: AdminUserUpdateRequest,
) -> None:
    """
    Защищает последнего активного администратора от деактивации или понижения.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        target: Изменяемый пользователь.
        payload: Изменяемые поля пользователя.

    Raises:
        ConflictError: С кодом `last_admin_protected`, если операция оставит
            систему без активных администраторов.

    Notes:
        Проверка применяется только к активному целевому администратору,
        которого деактивируют или переводят на другую роль.

    Examples:
        >>> await ensure_not_last_admin(session, target, payload)
    """
    is_demoting: bool = payload.role is not None and payload.role != UserRole.ADMIN
    is_deactivating: bool = payload.is_active is False

    if target.role != UserRole.ADMIN.value or not target.is_active:
        return

    if not (is_demoting or is_deactivating):
        return

    remaining_admins: int = await count_active_admins(session, excluding_user_id=target.id)

    if remaining_admins == 0:
        raise ConflictError(
            "Нельзя деактивировать или изменить роль последнего администратора.",
            code="last_admin_protected",
        )


async def update_admin_user(
    session: AsyncSession,
    actor: User,
    user_id: UUID,
    payload: AdminUserUpdateRequest,
) -> AdminUserResponse:
    """
    Обновляет пользователя в пределах прав актора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        user_id: UUID изменяемого пользователя.
        payload: Изменяемые поля пользователя.

    Returns:
        AdminUserResponse: Обновлённый пользователь.

    Raises:
        NotFoundError: Если пользователь не найден или не виден директору.
        ForbiddenError: Если директор пытается управлять администратором
            или назначить недопустимую роль.
        ConflictError: При попытке деактивировать или понизить последнего
            активного администратора (код `last_admin_protected`).

    Notes:
        При сбросе пароля или деактивации все refresh-сессии пользователя
        отзываются. Смена роли на `admin` выставляет `has_all_branches=True`.

    Examples:
        >>> user = await update_admin_user(session, actor, user_id, payload)
    """
    await ensure_user_admin_role(actor)
    target: User | None = await get_user_by_id(session, user_id)

    if target is None:
        raise NotFoundError()

    await ensure_user_manageable(session, actor, target)
    await ensure_role_update_allowed(actor, payload)
    await ensure_not_last_admin(session, target, payload)
    updated: User = await update_user_account(
        session,
        target,
        full_name=payload.full_name,
        role=payload.role,
        is_active=payload.is_active,
        password=payload.password,
    )

    if payload.password is not None or payload.is_active is False:
        await revoke_all_user_sessions(updated.id)

    log_audit(
        AuditEvent.ADMIN_USER_UPDATED,
        actor_id=actor.id,
        entity_type="user",
        entity_id=updated.id,
        details={"changed_fields": sorted(payload.model_dump(exclude_unset=True).keys())},
    )

    return AdminUserResponse.model_validate(updated)


async def export_admin_user_data(
    session: AsyncSession,
    actor: User,
    user_id: UUID,
) -> AdminUserExportResponse:
    """
    Экспортирует персональные данные пользователя в пределах прав актора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        user_id: UUID пользователя.

    Returns:
        AdminUserExportResponse: Данные пользователя, назначения в видимые
        филиалы и зарегистрированные устройства.

    Raises:
        NotFoundError: Если пользователь не найден или не виден директору.
        ForbiddenError: Если роль актора не позволяет управлять пользователями.

    Notes:
        Не включает `password_hash`, токены и FCM-токены устройств.

    Examples:
        >>> data = await export_admin_user_data(session, actor, user_id)
    """
    await ensure_user_admin_role(actor)
    target: User | None = await get_user_by_id(session, user_id)

    if target is None:
        raise NotFoundError()

    await ensure_user_manageable(session, actor, target)
    scope: VisibleBranches = await resolve_visible_branches(session, actor)
    access_statement: Any = select(StaffBranchAccess).where(
        StaffBranchAccess.user_id == target.id,
        StaffBranchAccess.branch_id.in_(scope.visible),
    )
    access_result: Any = await session.execute(access_statement)
    accesses: list[StaffBranchAccess] = list(access_result.scalars().all())
    staff_access: list[StaffAccessResponse] = [build_staff_access_response(access, target) for access in accesses]
    devices: list[UserDevice] = await list_user_devices(session, target.id)
    device_responses: list[DeviceResponse] = [DeviceResponse.model_validate(device) for device in devices]

    response: AdminUserExportResponse = AdminUserExportResponse(
        user=AdminUserResponse.model_validate(target),
        staff_access=staff_access,
        devices=device_responses,
    )
    log_audit(
        AuditEvent.ADMIN_DATA_EXPORTED,
        actor_id=actor.id,
        entity_type="user",
        entity_id=target.id,
        details={"staff_access_count": len(staff_access), "devices_count": len(device_responses)},
    )

    return response


async def anonymize_admin_user(
    session: AsyncSession,
    actor: User,
    user_id: UUID,
) -> None:
    """
    Обезличивает пользователя по запросу администратора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор.
        user_id: UUID обезличиваемого пользователя.

    Raises:
        NotFoundError: Если пользователь не найден.
        ForbiddenError: Если актор не администратор.
        ConflictError: При попытке обезличить последнего активного администратора
            (код `last_admin_protected`).

    Notes:
        Обезличивает email, имя и устройства, блокирует вход и отзывает
        все refresh-сессии. Финансовая и учебная история сохраняется.

    Examples:
        >>> await anonymize_admin_user(session, admin, user_id)
    """

    if actor.role != UserRole.ADMIN.value:
        raise ForbiddenError()

    target: User | None = await get_user_by_id(session, user_id)

    if target is None:
        raise NotFoundError()

    if target.role == UserRole.ADMIN.value and target.is_active:
        remaining_admins: int = await count_active_admins(session, excluding_user_id=target.id)

        if remaining_admins == 0:
            raise ConflictError(
                "Нельзя обезличить последнего активного администратора.",
                code="last_admin_protected",
            )

    anonymized: User = await anonymize_user_account(session, target)
    await anonymize_user_devices(session, anonymized.id)
    await revoke_all_user_sessions(anonymized.id)
    log_audit(
        AuditEvent.ADMIN_DATA_ANONYMIZED,
        actor_id=actor.id,
        entity_type="user",
        entity_id=user_id,
    )


__all__ = [
    "anonymize_admin_user",
    "create_admin_user",
    "ensure_not_last_admin",
    "ensure_role_update_allowed",
    "ensure_user_admin_role",
    "ensure_user_manageable",
    "export_admin_user_data",
    "list_admin_users",
    "resolve_admin_user_filters",
    "resolve_user_creation_branch",
    "update_admin_user",
]
