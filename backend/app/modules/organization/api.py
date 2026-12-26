"""
HTTP-эндпоинты модуля organization: филиалы, доступы сотрудников и пользователи.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import AuditEvent, AuditResult, ConflictError, UserRole, get_db_session, log_audit
from app.modules.identity import User

from .admin_services import (
    anonymize_admin_user,
    create_admin_user,
    export_admin_user_data,
    list_admin_users,
    update_admin_user,
)
from .consts import BRANCH_MANAGEMENT_ROLES, STAFF_ROLES
from .models import Branch
from .schemas import (
    AdminUserCreateRequest,
    AdminUserExportResponse,
    AdminUserListResponse,
    AdminUserResponse,
    AdminUserUpdateRequest,
    BranchCloseRequest,
    BranchCreateRequest,
    BranchFeatureResponse,
    BranchFeatureUpdateRequest,
    BranchResponse,
    BranchUpdateRequest,
    StaffAccessCreateRequest,
    StaffAccessResponse,
    StaffAccessUpdateRequest,
)
from .services import (
    assign_staff_access,
    close_branch,
    create_branch,
    get_manageable_branch,
    get_visible_branch,
    list_branch_features,
    list_branch_staff,
    list_visible_branches,
    reopen_branch,
    set_branch_feature,
    update_branch,
    update_staff_access,
)

branches_router: APIRouter = APIRouter(prefix="/branches", tags=["branches"])
staff_access_router: APIRouter = APIRouter(prefix="/staff-access", tags=["branches"])
admin_users_router: APIRouter = APIRouter(prefix="/admin/users", tags=["admin-users"])
router: APIRouter = APIRouter()


@branches_router.get("", response_model=list[BranchResponse], summary="Список видимых филиалов")
async def get_branches(
    current_user: User = Depends(require_auth("branches:read", roles=STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[Branch]:
    """
    Возвращает филиалы, видимые текущему сотруднику.

    Args:
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[Branch]: Видимые филиалы в алфавитном порядке.

    Notes:
        Администратор с `has_all_branches` видит все филиалы; остальные —
        назначенные через `staff_branch_access`.

    Examples:
        >>> response = client.get("/api/v1/branches", headers=headers)
    """
    return await list_visible_branches(session, current_user)


@branches_router.post(
    "",
    response_model=BranchResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание филиала",
)
async def post_branch(
    payload: BranchCreateRequest,
    _current_user: User = Depends(require_auth("branches:write", roles=frozenset({UserRole.ADMIN}))),
    session: AsyncSession = Depends(get_db_session),
) -> Branch:
    """
    Создаёт новый филиал (только администратор).

    Args:
        payload: Параметры нового филиала.
        _current_user: Проверенный администратор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Branch: Созданный филиал.

    Notes:
        Валидирует часовой пояс IANA, валюту ISO 4217 и город для офлайн-филиала.

    Examples:
        >>> response = client.post("/api/v1/branches", json={...}, headers=headers)
    """
    branch: Branch = await create_branch(session, payload)
    log_audit(
        AuditEvent.BRANCH_CREATED,
        actor_id=_current_user.id,
        branch_id=branch.id,
        entity_type="branch",
        entity_id=branch.id,
    )

    return branch


@branches_router.get("/{branch_id}", response_model=BranchResponse, summary="Получение филиала")
async def get_branch(
    branch_id: UUID,
    current_user: User = Depends(require_auth("branches:read", roles=STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Branch:
    """
    Возвращает филиал по UUID, если он видим пользователю.

    Args:
        branch_id: UUID филиала.
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Branch: Найденный филиал.

    Raises:
        NotFoundError: Если филиал не существует или не видим пользователю.

    Notes:
        Чужой филиал возвращает `404`.

    Examples:
        >>> response = client.get(f"/api/v1/branches/{branch_id}", headers=headers)
    """
    return await get_visible_branch(session, current_user, branch_id)


@branches_router.patch("/{branch_id}", response_model=BranchResponse, summary="Изменение филиала")
async def patch_branch(
    branch_id: UUID,
    payload: BranchUpdateRequest,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Branch:
    """
    Частично обновляет филиал с доступом `manage`.

    Args:
        branch_id: UUID филиала.
        payload: Изменяемые поля филиала.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Branch: Обновлённый филиал.

    Raises:
        NotFoundError: Если филиал не видим пользователю.
        ForbiddenError: Если нет уровня `manage`.
        ConflictError: При попытке сделать закрытый филиал публичным.

    Notes:
        Закрытие и открытие выполняются отдельными эндпоинтами.

    Examples:
        >>> response = client.patch(f"/api/v1/branches/{branch_id}", json={"is_public": True}, headers=headers)
    """
    branch: Branch = await get_manageable_branch(session, current_user, branch_id)
    updated: Branch = await update_branch(session, branch, payload)
    log_audit(
        AuditEvent.BRANCH_UPDATED,
        actor_id=current_user.id,
        branch_id=updated.id,
        entity_type="branch",
        entity_id=updated.id,
        details={"changed_fields": sorted(payload.model_dump(exclude_unset=True).keys())},
    )

    return updated


@branches_router.post(
    "/{branch_id}/close",
    response_model=BranchResponse,
    summary="Закрытие филиала с датой",
)
async def post_branch_close(
    branch_id: UUID,
    payload: BranchCloseRequest,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Branch:
    """
    Устанавливает дату закрытия филиала.

    Args:
        branch_id: UUID филиала.
        payload: Дата и время закрытия.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Branch: Филиал с установленной `closes_at`.

    Raises:
        ConflictError: С кодом `branch_has_active_resources`, если в филиале
            есть активные группы или преподаватели.

    Notes:
        Проверка активных ресурсов выполняется сразу и повторяется в момент
        наступления даты фоновой задачей.

    Examples:
        >>> response = client.post(f"/api/v1/branches/{branch_id}/close", json={"closes_at": "..."}, headers=headers)
    """
    branch: Branch = await get_manageable_branch(session, current_user, branch_id)

    try:
        closed: Branch = await close_branch(session, branch, payload)
    except ConflictError as error:
        if error.code == "branch_has_active_resources":
            log_audit(
                AuditEvent.BRANCH_CLOSURE_BLOCKED,
                actor_id=current_user.id,
                branch_id=branch.id,
                entity_type="branch",
                entity_id=branch.id,
                result=AuditResult.FAILURE,
                details={"reason_code": error.code},
            )

        raise

    log_audit(
        AuditEvent.BRANCH_CLOSURE_SET,
        actor_id=current_user.id,
        branch_id=closed.id,
        entity_type="branch",
        entity_id=closed.id,
        details={"closes_at": closed.closes_at.isoformat() if closed.closes_at is not None else None},
    )

    return closed


@branches_router.post(
    "/{branch_id}/reopen",
    response_model=BranchResponse,
    summary="Открытие филиала",
)
async def post_branch_reopen(
    branch_id: UUID,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Branch:
    """
    Открывает филиал, сбрасывая `closes_at`.

    Args:
        branch_id: UUID филиала.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Branch: Открытый филиал.

    Raises:
        NotFoundError: Если филиал не видим пользователю.
        ForbiddenError: Если нет уровня `manage`.

    Notes:
        Операция идемпотентна для уже открытого филиала.

    Examples:
        >>> response = client.post(f"/api/v1/branches/{branch_id}/reopen", headers=headers)
    """
    branch: Branch = await get_manageable_branch(session, current_user, branch_id)
    reopened: Branch = await reopen_branch(session, branch)
    log_audit(
        AuditEvent.BRANCH_REOPENED,
        actor_id=current_user.id,
        branch_id=reopened.id,
        entity_type="branch",
        entity_id=reopened.id,
    )

    return reopened


@branches_router.get(
    "/{branch_id}/staff",
    response_model=list[StaffAccessResponse],
    summary="Сотрудники филиала",
)
async def get_branch_staff(
    branch_id: UUID,
    current_user: User = Depends(require_auth("branches:read", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[StaffAccessResponse]:
    """
    Возвращает список сотрудников филиала с уровнями доступа.

    Args:
        branch_id: UUID филиала.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[StaffAccessResponse]: Назначения сотрудников филиала.

    Raises:
        NotFoundError: Если филиал не видим пользователю.
        ForbiddenError: Если нет уровня `manage`.

    Notes:
        Доступ контролируется по `manage`-уровню филиала.

    Examples:
        >>> response = client.get(f"/api/v1/branches/{branch_id}/staff", headers=headers)
    """
    await get_manageable_branch(session, current_user, branch_id)

    return await list_branch_staff(session, branch_id)


@branches_router.post(
    "/{branch_id}/staff",
    response_model=StaffAccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Назначение сотрудника в филиал",
)
async def post_branch_staff(
    branch_id: UUID,
    payload: StaffAccessCreateRequest,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> StaffAccessResponse:
    """
    Назначает существующего сотрудника в филиал.

    Args:
        branch_id: UUID филиала.
        payload: Сотрудник, уровень доступа и признак удалённой работы.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        StaffAccessResponse: Созданное назначение.

    Raises:
        NotFoundError: Если филиал или сотрудник не найдены.
        ForbiddenError: Если директор пытается назначить администратора.
        UnprocessableError: Если пользователь не является сотрудником.
        ConflictError: Если сотрудник уже назначен в филиал.

    Notes:
        Пара `(user_id, branch_id)` уникальна.

    Examples:
        >>> response = client.post(f"/api/v1/branches/{branch_id}/staff", json={...}, headers=headers)
    """
    branch: Branch = await get_manageable_branch(session, current_user, branch_id)

    return await assign_staff_access(session, current_user, branch, payload)


@staff_access_router.patch(
    "/{access_id}",
    response_model=StaffAccessResponse,
    summary="Изменение доступа сотрудника",
)
async def patch_staff_access(
    access_id: UUID,
    payload: StaffAccessUpdateRequest,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> StaffAccessResponse:
    """
    Изменяет уровень доступа или признак удалённой работы сотрудника.

    Args:
        access_id: UUID записи `staff_branch_access`.
        payload: Новые значения доступа.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        StaffAccessResponse: Обновлённое назначение.

    Raises:
        NotFoundError: Если назначение или филиал не видимы пользователю.
        ForbiddenError: Если нет прав управления или директор меняет администратора.

    Notes:
        Чужой филиал скрывается за `404`.

    Examples:
        >>> response = client.patch(f"/api/v1/staff-access/{access_id}", json={"is_remote": True}, headers=headers)
    """
    return await update_staff_access(session, current_user, access_id, payload)


@branches_router.get(
    "/{branch_id}/features",
    response_model=list[BranchFeatureResponse],
    summary="Feature-флаги филиала",
)
async def get_branch_features(
    branch_id: UUID,
    current_user: User = Depends(require_auth("branches:read", roles=STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[BranchFeatureResponse]:
    """
    Возвращает feature-флаги филиала.

    Args:
        branch_id: UUID филиала.
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[BranchFeatureResponse]: Флаги филиала, упорядоченные по ключу.

    Raises:
        NotFoundError: Если филиал не видим пользователю.

    Notes:
        Отсутствующие в БД флаги не включаются в ответ и считаются выключенными.

    Examples:
        >>> response = client.get(f"/api/v1/branches/{branch_id}/features", headers=headers)
    """
    await get_visible_branch(session, current_user, branch_id)

    return await list_branch_features(session, branch_id)


@branches_router.put(
    "/{branch_id}/features/{feature_key}",
    response_model=BranchFeatureResponse,
    summary="Изменение feature-флага филиала",
)
async def put_branch_feature(
    branch_id: UUID,
    feature_key: str,
    payload: BranchFeatureUpdateRequest,
    current_user: User = Depends(require_auth("branches:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> BranchFeatureResponse:
    """
    Включает или выключает feature-флаг филиала.

    Args:
        branch_id: UUID филиала.
        feature_key: Ключ feature-флага.
        payload: Новое состояние флага.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        BranchFeatureResponse: Сохранённое состояние флага.

    Raises:
        NotFoundError: Если филиал не видим пользователю.
        ForbiddenError: Если нет уровня `manage`.
        UnprocessableError: Если ключ флага некорректен.

    Notes:
        Создаёт запись флага, если её ещё не было.

    Examples:
        >>> response = client.put(
        ...     f"/api/v1/branches/{branch_id}/features/telegram_enabled",
        ...     json={"enabled": True},
        ...     headers=headers,
        ... )
    """
    branch: Branch = await get_manageable_branch(session, current_user, branch_id)
    feature: BranchFeatureResponse = await set_branch_feature(session, branch, feature_key, payload.enabled)
    log_audit(
        AuditEvent.BRANCH_UPDATED,
        actor_id=current_user.id,
        branch_id=branch.id,
        entity_type="branch",
        entity_id=branch.id,
        details={"changed_fields": ["features"], "feature_key": feature.feature_key, "enabled": feature.enabled},
    )

    return feature


@admin_users_router.get("", response_model=AdminUserListResponse, summary="Список пользователей")
async def get_admin_users(
    branch_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(require_auth("users:read", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AdminUserListResponse:
    """
    Возвращает пользователей в пределах прав администратора или директора.

    Args:
        branch_id: Необязательный фильтр по UUID филиала.
        search: Необязательная подстрока поиска по email или ФИО.
        page: Номер страницы (с 1).
        page_size: Размер страницы (1–100).
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AdminUserListResponse: Страница пользователей и общее число записей.

    Raises:
        NotFoundError: Если филиал не видим пользователю.
        ForbiddenError: Если нет прав управления филиалом.

    Notes:
        Директор видит только сотрудников управляемых филиалов без роли `admin`.

    Examples:
        >>> response = client.get("/api/v1/admin/users?page=1&page_size=20", headers=headers)
    """
    return await list_admin_users(
        session,
        current_user,
        branch_id=branch_id,
        search=search,
        page=page,
        page_size=page_size,
    )


@admin_users_router.post(
    "",
    response_model=AdminUserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание пользователя",
)
async def post_admin_user(
    payload: AdminUserCreateRequest,
    current_user: User = Depends(require_auth("users:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AdminUserResponse:
    """
    Создаёт пользователя и при необходимости назначает его в филиал.

    Args:
        payload: Данные нового пользователя и назначение в филиал.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AdminUserResponse: Созданный пользователь.

    Raises:
        ForbiddenError: Если директор создаёт администратора или недопустимую роль.
        NotFoundError: Если филиал не видим пользователю.
        ConflictError: Если email уже занят.

    Notes:
        Директор может создавать только сотрудников своих управляемых филиалов.

    Examples:
        >>> response = client.post("/api/v1/admin/users", json={...}, headers=headers)
    """
    return await create_admin_user(session, current_user, payload)


@admin_users_router.patch(
    "/{user_id}",
    response_model=AdminUserResponse,
    summary="Изменение пользователя",
)
async def patch_admin_user(
    user_id: UUID,
    payload: AdminUserUpdateRequest,
    current_user: User = Depends(require_auth("users:write", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AdminUserResponse:
    """
    Изменяет пользователя в пределах прав актора.

    Args:
        user_id: UUID изменяемого пользователя.
        payload: Изменяемые поля пользователя.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AdminUserResponse: Обновлённый пользователь.

    Raises:
        NotFoundError: Если пользователь не найден или не видим директору.
        ForbiddenError: Если директор меняет администратора или роль вне прав.
        ConflictError: При попытке изменить последнего активного администратора.

    Notes:
        Сброс пароля и деактивация отзывают все refresh-сессии пользователя.

    Examples:
        >>> response = client.patch(f"/api/v1/admin/users/{user_id}", json={"is_active": False}, headers=headers)
    """
    return await update_admin_user(session, current_user, user_id, payload)


@admin_users_router.get(
    "/{user_id}/export",
    response_model=AdminUserExportResponse,
    summary="Экспорт данных пользователя",
)
async def get_admin_user_export(
    user_id: UUID,
    current_user: User = Depends(require_auth("users:read", roles=BRANCH_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AdminUserExportResponse:
    """
    Экспортирует персональные данные пользователя в пределах прав актора.

    Args:
        user_id: UUID пользователя.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AdminUserExportResponse: Данные пользователя, назначения и устройства.

    Raises:
        NotFoundError: Если пользователь не виден актору.
        ForbiddenError: Если недостаточно прав.

    Notes:
        Не содержит парольного хэша, токенов и FCM-токенов.

    Examples:
        >>> response = client.get(f"/api/v1/admin/users/{user_id}/export", headers=headers)
    """
    return await export_admin_user_data(session, current_user, user_id)


@admin_users_router.post(
    "/{user_id}/anonymize",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Обезличивание пользователя",
)
async def post_admin_user_anonymize(
    user_id: UUID,
    current_user: User = Depends(require_auth("users:write", roles=frozenset({UserRole.ADMIN}))),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Обезличивает пользователя с сохранением финансовой и учебной истории.

    Args:
        user_id: UUID пользователя.
        current_user: Администратор.
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        NotFoundError: Если пользователь не найден.
        ConflictError: При попытке обезличить последнего активного администратора.

    Notes:
        Email, имя и устройства обезличиваются, вход блокируется, refresh-сессии
        отзываются.

    Examples:
        >>> response = client.post(f"/api/v1/admin/users/{user_id}/anonymize", headers=headers)
    """
    await anonymize_admin_user(session, current_user, user_id)


router.include_router(branches_router)
router.include_router(staff_access_router)
router.include_router(admin_users_router)

__all__ = [
    "admin_users_router",
    "branches_router",
    "router",
    "staff_access_router",
]
