"""
HTTP-эндпоинты модуля crm: лиды, назначение, принятие и отклонение.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import LEAD_ACCEPT_ROLES, LEAD_ASSIGN_ROLES, LEAD_READ_ROLES, LEAD_WRITE_ROLES
from .lead_accept_services import accept_lead
from .lead_services import (
    assign_lead,
    build_lead_response,
    create_staff_lead,
    get_visible_lead,
    list_leads,
    reject_lead,
    update_lead,
)
from .schemas import (
    LeadAcceptRequest,
    LeadAcceptResponse,
    LeadAssignRequest,
    LeadCreateRequest,
    LeadRejectRequest,
    LeadResponse,
    LeadUpdateRequest,
)
from .types import LeadStatus

router: APIRouter = APIRouter(prefix="/leads", tags=["crm"])


@router.get("", response_model=list[LeadResponse], summary="Список лидов")
async def get_leads(
    lead_status: LeadStatus | None = Query(default=None, alias="status"),
    branch_id: UUID | None = Query(default=None),
    course_id: UUID | None = Query(default=None),
    assigned_manager_id: UUID | None = Query(default=None),
    current_user: User = Depends(require_auth("crm:read", roles=LEAD_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[LeadResponse]:
    """
    Возвращает лиды в доступной области с фильтрами.

    Args:
        lead_status: Необязательный фильтр по статусу.
        branch_id: Необязательный фильтр по филиалу.
        course_id: Необязательный фильтр по курсу.
        assigned_manager_id: Необязательный фильтр по менеджеру.
        current_user: Аутентифицированный сотрудник CRM.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[LeadResponse]: Лиды от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области директора.

    Notes:
        Менеджер видит только назначенные ему лиды.

    Examples:
        >>> response = client.get("/api/v1/leads", headers=headers)
    """

    return await list_leads(
        session,
        current_user,
        lead_status=lead_status,
        branch_id=branch_id,
        course_id=course_id,
        assigned_manager_id=assigned_manager_id,
    )


@router.post(
    "",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание лида",
)
async def post_lead(
    payload: LeadCreateRequest,
    current_user: User = Depends(require_auth("crm:write", roles=LEAD_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadResponse:
    """
    Создаёт лид сотрудником CRM.

    Args:
        payload: Данные лида.
        current_user: Администратор, директор или менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadResponse: Созданный лид.

    Raises:
        NotFoundError: Если курс или филиал недоступны.
        ForbiddenError: Если роль не может создавать лиды.
        UnprocessableError: Если нет контакта или менеджер не подходит.

    Notes:
        Если менеджер не указан и филиал задан, назначается round-robin;
        телефон шифруется, наружу возвращается расшифрованным.

    Examples:
        >>> response = client.post("/api/v1/leads", json={...}, headers=headers)
    """
    return await create_staff_lead(session, current_user, payload)


@router.get("/{lead_id}", response_model=LeadResponse, summary="Получение лида")
async def get_lead(
    lead_id: UUID,
    current_user: User = Depends(require_auth("crm:read", roles=LEAD_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadResponse:
    """
    Возвращает лид, если он видим пользователю.

    Args:
        lead_id: UUID лида.
        current_user: Аутентифицированный сотрудник CRM.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadResponse: Найденный лид.

    Raises:
        NotFoundError: Если лид не существует или не входит в видимую область.

    Notes:
        Чужой лид скрывается за `404`.

    Examples:
        >>> response = client.get(f"/api/v1/leads/{lead_id}", headers=headers)
    """
    lead = await get_visible_lead(session, current_user, lead_id)
    return build_lead_response(lead)


@router.patch("/{lead_id}", response_model=LeadResponse, summary="Изменение лида")
async def patch_lead(
    lead_id: UUID,
    payload: LeadUpdateRequest,
    current_user: User = Depends(require_auth("crm:write", roles=LEAD_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadResponse:
    """
    Частично обновляет лид в доступной области.

    Args:
        lead_id: UUID лида.
        payload: Изменяемые поля лида.
        current_user: Администратор, директор или назначенный менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadResponse: Обновлённый лид.

    Raises:
        NotFoundError: Если лид не видим пользователю.
        ForbiddenError: Если менеджер пытается менять чужие поля.
        UnprocessableError: Если статус требует решения через `/accept`/`/reject`
            или контакты отсутствуют.

    Notes:
        Смена статуса воронки пишет `lead.status_changed`.

    Examples:
        >>> response = client.patch(f"/api/v1/leads/{lead_id}", json={"comment": "..."}, headers=headers)
    """
    return await update_lead(session, current_user, lead_id, payload)


@router.post(
    "/{lead_id}/assign",
    response_model=LeadResponse,
    summary="Назначение менеджера на лид",
)
async def post_assign_lead(
    lead_id: UUID,
    payload: LeadAssignRequest,
    current_user: User = Depends(require_auth("crm:write", roles=LEAD_ASSIGN_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadResponse:
    """
    Назначает менеджера на лид вручную.

    Args:
        lead_id: UUID лида.
        payload: UUID назначаемого менеджера.
        current_user: Администратор или директор филиала лида.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadResponse: Обновлённый лид.

    Raises:
        NotFoundError: Если лид или менеджер не найдены.
        ConflictError: Если лид уже принят или закрыт.
        UnprocessableError: Если менеджер не подходит или без доступа к филиалу.

    Notes:
        Пишет событие `lead.assigned`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/leads/{lead_id}/assign",
        ...     json={"manager_id": str(manager_id)},
        ...     headers=headers,
        ... )
    """
    return await assign_lead(session, current_user, lead_id, payload)


@router.post(
    "/{lead_id}/accept",
    response_model=LeadAcceptResponse,
    summary="Принятие лида",
)
async def post_accept_lead(
    lead_id: UUID,
    payload: LeadAcceptRequest,
    current_user: User = Depends(require_auth("crm:write", roles=LEAD_ACCEPT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadAcceptResponse:
    """
    Принимает лид: создаёт студента, зачисляет в группу и выставляет счёт.

    Args:
        lead_id: UUID лида.
        payload: Группа, тариф, срок оплаты и данные аккаунта.
        current_user: Администратор или директор филиала группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadAcceptResponse: Обновлённый лид, студент, группа, счёт и временный пароль.

    Raises:
        NotFoundError: Если лид, группа или тариф не найдены.
        ForbiddenError: Если роль не может принимать лиды или нет доступа к группе.
        ConflictError: Если лид уже принят/закрыт, группа не открыта для набора
            или заполнена, либо email занят.
        UnprocessableError: Если не хватает данных для студента/тарифа или
            группа не соответствует лиду.

    Notes:
        При создании нового аккаунта без пароля возвращается сгенерированный
        временный пароль; создаётся фикс менеджеру при активном правиле.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/leads/{lead_id}/accept",
        ...     json={"group_id": group_id},
        ...     headers=director_headers,
        ... )
    """
    return await accept_lead(session, current_user, lead_id, payload)


@router.post(
    "/{lead_id}/reject",
    response_model=LeadResponse,
    summary="Отклонение лида",
)
async def post_reject_lead(
    lead_id: UUID,
    payload: LeadRejectRequest,
    current_user: User = Depends(require_auth("crm:write", roles=LEAD_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LeadResponse:
    """
    Отклоняет лид.

    Args:
        lead_id: UUID лида.
        payload: Необязательная причина отклонения.
        current_user: Администратор, директор или назначенный менеджер.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LeadResponse: Отклонённый лид.

    Raises:
        NotFoundError: Если лид не видим пользователю.
        ConflictError: Если лид уже принят или закрыт (`lead_not_rejectable`).

    Notes:
        Причина сохраняется в комментарии; пишется `lead.status_changed`.

    Examples:
        >>> response = client.post(f"/api/v1/leads/{lead_id}/reject", json={"reason": "Не отвечает"}, headers=headers)
    """
    return await reject_lead(session, current_user, lead_id, payload)


__all__ = ["router"]
