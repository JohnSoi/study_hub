"""
HTTP-эндпоинты связей «родитель/куратор — студент».
"""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import (
    GUARDIAN_LINK_CONFIRM_ROLES,
    GUARDIAN_LINK_CREATE_ROLES,
    GUARDIAN_LINK_READ_ROLES,
    GUARDIAN_LINK_REVOKE_ROLES,
)
from .guardian_services import (
    confirm_guardian_link,
    create_guardian_link,
    list_guardian_links,
    revoke_guardian_link,
)
from .schemas import GuardianLinkCreateRequest, GuardianLinkResponse

router: APIRouter = APIRouter(prefix="/guardian-links", tags=["guardians"])


@router.get("", response_model=list[GuardianLinkResponse], summary="Список связей с подопечными")
async def get_guardian_links(
    current_user: User = Depends(require_auth("guardians:read", roles=GUARDIAN_LINK_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[GuardianLinkResponse]:
    """
    Возвращает связи «родитель/куратор — студент» согласно роли пользователя.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[GuardianLinkResponse]: Связи от новых к старым.

    Notes:
        Родитель видит свои связи, студент — связи, где он студент; администратор
        видит все связи, директор — связи студентов видимых филиалов.

    Examples:
        >>> response = client.get("/api/v1/guardian-links", headers=parent_headers)
    """
    return await list_guardian_links(session, current_user)


@router.post(
    "",
    response_model=GuardianLinkResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Запрос связи родителя со студентом",
)
async def post_guardian_link(
    payload: GuardianLinkCreateRequest,
    current_user: User = Depends(require_auth("guardians:write", roles=GUARDIAN_LINK_CREATE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GuardianLinkResponse:
    """
    Создаёт запрос связи родителя со студентом по email.

    Args:
        payload: Email студента и тип связи.
        current_user: Родитель или куратор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GuardianLinkResponse: Созданная связь в статусе `pending`.

    Raises:
        NotFoundError: Если студент с указанным email не найден.
        ConflictError: Если активная или ожидающая связь уже существует.

    Notes:
        Связь активируется после подтверждения студентом.

    Examples:
        >>> response = client.post(
        ...     "/api/v1/guardian-links",
        ...     json={"student_email": "student@example.com"},
        ...     headers=parent_headers,
        ... )
    """
    return await create_guardian_link(session, current_user, payload)


@router.post(
    "/{link_id}/confirm",
    response_model=GuardianLinkResponse,
    summary="Подтверждение связи студентом",
)
async def post_confirm_guardian_link(
    link_id: UUID,
    current_user: User = Depends(require_auth("guardians:write", roles=GUARDIAN_LINK_CONFIRM_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GuardianLinkResponse:
    """
    Подтверждает связь родителя студентом.

    Args:
        link_id: UUID связи.
        current_user: Студент, подтверждающий связь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GuardianLinkResponse: Связь в статусе `active`.

    Raises:
        NotFoundError: Если связь не найдена или принадлежит другому студенту.
        ConflictError: Если связь не в статусе `pending`.

    Notes:
        Фиксирует время подтверждения `confirmed_at`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/guardian-links/{link_id}/confirm",
        ...     headers=student_headers,
        ... )
    """
    return await confirm_guardian_link(session, current_user, link_id)


@router.delete(
    "/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отзыв связи",
)
async def delete_guardian_link(
    link_id: UUID,
    current_user: User = Depends(require_auth("guardians:write", roles=GUARDIAN_LINK_REVOKE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Отзывает связь «родитель/куратор — студент».

    Args:
        link_id: UUID связи.
        current_user: Родитель, студент, администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        None: Пустой ответ `204`.

    Raises:
        NotFoundError: Если связь не найдена или недоступна пользователю.

    Notes:
        Идемпотентно переводит связь в статус `revoked`.

    Examples:
        >>> response = client.delete(f"/api/v1/guardian-links/{link_id}", headers=parent_headers)
    """
    await revoke_guardian_link(session, current_user, link_id)


__all__ = ["router"]
