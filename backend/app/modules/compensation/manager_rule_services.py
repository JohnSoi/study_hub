"""
Сервисы правил оплаты менеджеров модуля compensation.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import NotFoundError, UnprocessableError, UserRole
from app.modules.identity import User, get_user_by_id
from app.modules.organization import resolve_visible_branches

from .access import get_manager_rule_branch
from .models import ManagerRule
from .schemas import ManagerRuleCreateRequest, ManagerRuleResponse
from .utils import normalize_compensation_utc


async def get_manager_rule_or_404(session: AsyncSession, rule_id: UUID) -> ManagerRule:
    """
    Возвращает правило менеджера по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        rule_id: UUID правила.

    Returns:
        ManagerRule: Найденное правило.

    Raises:
        NotFoundError: Если правило не существует.

    Notes:
        Используется внутренними сервисами компенсаций.

    Examples:
        >>> rule = await get_manager_rule_or_404(session, rule_id)
    """
    statement: Any = select(ManagerRule).where(ManagerRule.id == rule_id)
    result: Any = await session.execute(statement)
    rule: ManagerRule | None = result.scalar_one_or_none()

    if rule is None:
        raise NotFoundError()

    return rule


def validate_manager_rule_window(
    valid_from: datetime | None,
    valid_to: datetime | None,
) -> tuple[datetime, datetime | None]:
    """
    Проверяет и нормализует срок действия правила менеджера.

    Args:
        valid_from: Необязательное начало действия.
        valid_to: Необязательное окончание действия.

    Returns:
        tuple[datetime, datetime | None]: Начало (UTC) и окончание (UTC) или `None`.

    Raises:
        UnprocessableError: Если окончание не позже начала (`invalid_valid_window`).

    Notes:
        При отсутствии начала правило действует с текущего момента.

    Examples:
        >>> start, end = validate_manager_rule_window(None, None)
    """
    start: datetime = normalize_compensation_utc(valid_from) if valid_from is not None else datetime.now(UTC)
    end: datetime | None = normalize_compensation_utc(valid_to) if valid_to is not None else None

    if end is not None and end <= start:
        raise UnprocessableError("Окончание действия правила должно быть позже начала.", code="invalid_valid_window")

    return start, end


async def ensure_manager_user(session: AsyncSession, manager_id: UUID) -> User:
    """
    Проверяет, что получатель правила — активный менеджер.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        manager_id: UUID менеджера.

    Returns:
        User: Найденный активный менеджер.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не менеджер или неактивен.

    Notes:
        Используется созданием правила и назначением лида.

    Examples:
        >>> manager = await ensure_manager_user(session, manager_id)
    """
    user: User | None = await get_user_by_id(session, manager_id)

    if user is None:
        raise NotFoundError()

    if user.role != UserRole.MANAGER.value:
        raise UnprocessableError("Пользователь не является менеджером.", code="user_not_manager")

    if not user.is_active:
        raise UnprocessableError("Менеджер неактивен.", code="user_inactive")

    return user


async def list_manager_rules(
    session: AsyncSession,
    actor: User,
    *,
    branch_id: UUID | None = None,
    manager_id: UUID | None = None,
) -> list[ManagerRuleResponse]:
    """
    Возвращает правила оплаты менеджеров в доступной области.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        branch_id: Необязательный фильтр по филиалу.
        manager_id: Необязательный фильтр по менеджеру.

    Returns:
        list[ManagerRuleResponse]: Правила от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Администратор и директор видят правила видимых филиалов, менеджер —
        только свои правила.

    Examples:
        >>> rules = await list_manager_rules(session, actor)
    """
    statement: Any = select(ManagerRule)

    if actor.role == UserRole.MANAGER.value:
        statement = statement.where(ManagerRule.manager_id == actor.id)
    else:
        if branch_id is not None:
            await get_manager_rule_branch(session, actor, branch_id)
            statement = statement.where(ManagerRule.branch_id == branch_id)
        else:
            scope = await resolve_visible_branches(session, actor)
            statement = statement.where(ManagerRule.branch_id.in_(scope.visible))

    if manager_id is not None:
        statement = statement.where(ManagerRule.manager_id == manager_id)

    statement = statement.order_by(ManagerRule.created_at.desc())
    result: Any = await session.execute(statement)

    return [ManagerRuleResponse.model_validate(item) for item in result.scalars().all()]


async def create_manager_rule(
    session: AsyncSession,
    actor: User,
    payload: ManagerRuleCreateRequest,
) -> ManagerRuleResponse:
    """
    Создаёт правило оплаты менеджера.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор.
        payload: Параметры комбинированной ставки менеджера.

    Returns:
        ManagerRuleResponse: Созданное правило.

    Raises:
        NotFoundError: Если менеджер или филиал не найдены.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        UnprocessableError: Если пользователь не активный менеджер или срок
            действия некорректен.

    Notes:
        Доступно только администратору; проверка роли выполняется в API.

    Examples:
        >>> rule = await create_manager_rule(session, actor, payload)
    """
    manager: User = await ensure_manager_user(session, payload.manager_id)
    branch = await get_manager_rule_branch(session, actor, payload.branch_id)
    start, end = validate_manager_rule_window(payload.valid_from, payload.valid_to)
    rule: ManagerRule = ManagerRule(
        manager_id=manager.id,
        branch_id=branch.id,
        fixed_per_accepted_minor=payload.fixed_per_accepted_minor,
        percent_first_payment_bp=payload.percent_first_payment_bp,
        retention_bonus_minor=payload.retention_bonus_minor,
        retention_months=payload.retention_months,
        valid_from=start,
        valid_to=end,
    )
    session.add(rule)
    await session.commit()
    await session.refresh(rule)

    return ManagerRuleResponse.model_validate(rule)


__all__ = [
    "create_manager_rule",
    "ensure_manager_user",
    "get_manager_rule_or_404",
    "list_manager_rules",
    "validate_manager_rule_window",
]
