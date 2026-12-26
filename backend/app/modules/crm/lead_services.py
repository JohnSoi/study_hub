"""
Сервисы лидов модуля crm: список, создание, назначение, принятие и обезличивание.
"""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    CreatedVia,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    log_audit,
    settings,
)
from app.modules.catalog import get_course_or_404
from app.modules.identity import User, get_user_by_id
from app.modules.notifications import add_outbox_event
from app.modules.organization import (
    StaffBranchAccess,
    VisibleBranches,
    get_manageable_branch,
    resolve_visible_branches,
)

from .consts import (
    LEAD_ANONYMIZED_NAME,
    LEAD_ASSIGNED_EVENT_TYPE,
    LEAD_CLOSED_STATUSES,
    LEAD_CREATED_EVENT_TYPE,
    LEAD_DECISION_STATUSES,
    LEAD_STATUS_ACCEPTED,
    LEAD_STATUS_CHANGED_EVENT_TYPE,
    LEAD_STATUS_REJECTED,
)
from .models import Lead
from .schemas import (
    LeadAssignRequest,
    LeadCreateRequest,
    LeadRejectRequest,
    LeadResponse,
    LeadUpdateRequest,
)
from .types import LeadSource, LeadStatus
from .utils import (
    decrypt_lead_phone,
    encrypt_lead_phone,
    normalize_lead_email,
    normalize_lead_phone,
)


def build_lead_response(lead: Lead) -> LeadResponse:
    """
    Собирает DTO лида с расшифрованным телефоном.

    Args:
        lead: ORM-модель лида.

    Returns:
        LeadResponse: Представление лида для сотрудника CRM.

    Notes:
        Телефон расшифровывается только в ответе API и не логируется.

    Examples:
        >>> response = build_lead_response(lead)
    """
    return LeadResponse(
        id=lead.id,
        name=lead.name,
        phone=decrypt_lead_phone(lead),
        email=lead.email,
        source=LeadSource(lead.source),
        course_id=lead.course_id,
        branch_id=lead.branch_id,
        status=LeadStatus(lead.status),
        assigned_manager_id=lead.assigned_manager_id,
        student_id=lead.student_id,
        group_id=lead.group_id,
        comment=lead.comment,
        created_via=lead.created_via,
        anonymized_at=lead.anonymized_at,
        created_at=lead.created_at,
        updated_at=lead.updated_at,
    )


async def get_lead_or_404(session: AsyncSession, lead_id: UUID) -> Lead:
    """
    Возвращает лид по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead_id: UUID лида.

    Returns:
        Lead: Найденный лид.

    Raises:
        NotFoundError: Если лид не существует.

    Notes:
        Используется всеми операциями CRM над конкретным лидом.

    Examples:
        >>> lead = await get_lead_or_404(session, lead_id)
    """
    statement: Any = select(Lead).where(Lead.id == lead_id)
    result: Any = await session.execute(statement)
    lead: Lead | None = result.scalar_one_or_none()

    if lead is None:
        raise NotFoundError()

    return lead


async def get_visible_lead(session: AsyncSession, actor: User, lead_id: UUID) -> Lead:
    """
    Возвращает лид, видимый пользователю, или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник.
        lead_id: UUID лида.

    Returns:
        Lead: Доступный лид.

    Raises:
        NotFoundError: Если лид не найден или не входит в видимую область.
        ForbiddenError: Если роль не имеет доступа к CRM.

    Notes:
        Менеджер видит только назначенные ему лиды; директор — лиды видимых
        филиалов; администратор — все.

    Examples:
        >>> lead = await get_visible_lead(session, actor, lead_id)
    """
    lead: Lead = await get_lead_or_404(session, lead_id)

    if actor.role == UserRole.ADMIN.value:
        return lead

    if actor.role == UserRole.DIRECTOR.value:
        scope: VisibleBranches = await resolve_visible_branches(session, actor)

        if lead.branch_id is None or lead.branch_id not in scope.visible:
            raise NotFoundError()

        return lead

    if actor.role == UserRole.MANAGER.value:
        if lead.assigned_manager_id != actor.id:
            raise NotFoundError()

        return lead

    raise ForbiddenError()


def apply_lead_filters(
    statement: Any,
    *,
    lead_status: LeadStatus | None,
    branch_id: UUID | None,
    course_id: UUID | None,
    assigned_manager_id: UUID | None,
) -> Any:
    """
    Добавляет фильтры списка лидов к SQL-запросу.

    Args:
        statement: Исходный SQLAlchemy-запрос.
        lead_status: Необязательный фильтр по статусу.
        branch_id: Необязательный фильтр по филиалу.
        course_id: Необязательный фильтр по курсу.
        assigned_manager_id: Необязательный фильтр по менеджеру.

    Returns:
        Any: Запрос с применёнными фильтрами.

    Notes:
        Используется списком лидов CRM.

    Examples:
        >>> statement = apply_lead_filters(
        ...     statement,
        ...     lead_status=None,
        ...     branch_id=None,
        ...     course_id=None,
        ...     assigned_manager_id=None,
        ... )
    """

    if lead_status is not None:
        statement = statement.where(Lead.status == lead_status.value)

    if branch_id is not None:
        statement = statement.where(Lead.branch_id == branch_id)

    if course_id is not None:
        statement = statement.where(Lead.course_id == course_id)

    if assigned_manager_id is not None:
        statement = statement.where(Lead.assigned_manager_id == assigned_manager_id)

    return statement


async def list_leads(
    session: AsyncSession,
    actor: User,
    *,
    lead_status: LeadStatus | None = None,
    branch_id: UUID | None = None,
    course_id: UUID | None = None,
    assigned_manager_id: UUID | None = None,
) -> list[LeadResponse]:
    """
    Возвращает лиды в доступной области с фильтрами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник.
        lead_status: Необязательный фильтр по статусу.
        branch_id: Необязательный фильтр по филиалу.
        course_id: Необязательный фильтр по курсу.
        assigned_manager_id: Необязательный фильтр по менеджеру.

    Returns:
        list[LeadResponse]: Лиды от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области директора.

    Notes:
        Администратор видит все лиды, директор — видимые филиалы, менеджер —
        только назначенные ему.

    Examples:
        >>> leads = await list_leads(session, actor)
    """
    statement: Any = select(Lead)

    if actor.role == UserRole.ADMIN.value:
        statement = statement
    elif actor.role == UserRole.DIRECTOR.value:
        scope: VisibleBranches = await resolve_visible_branches(session, actor)

        if branch_id is not None:
            if branch_id not in scope.visible:
                raise NotFoundError()

            statement = statement.where(Lead.branch_id == branch_id)
        else:
            statement = statement.where(Lead.branch_id.in_(scope.visible))
    elif actor.role == UserRole.MANAGER.value:
        statement = statement.where(Lead.assigned_manager_id == actor.id)
    else:
        raise ForbiddenError()

    statement = apply_lead_filters(
        statement,
        lead_status=lead_status,
        branch_id=branch_id if actor.role != UserRole.DIRECTOR.value else None,
        course_id=course_id,
        assigned_manager_id=assigned_manager_id,
    )
    statement = statement.order_by(Lead.created_at.desc())
    result: Any = await session.execute(statement)

    return [build_lead_response(item) for item in result.scalars().all()]


async def choose_round_robin_manager(session: AsyncSession, branch_id: UUID) -> UUID | None:
    """
    Выбирает менеджера филиала с наименьшим числом назначенных лидов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.

    Returns:
        UUID | None: UUID выбранного активного менеджера или `None`.

    Notes:
        Учитываются активные менеджеры с доступом к филиалу через
        `staff_branch_access`; при равенстве выбирается меньший UUID.

    Examples:
        >>> manager_id = await choose_round_robin_manager(session, branch_id)
    """
    candidates_stmt: Any = (
        select(User.id)
        .join(StaffBranchAccess, StaffBranchAccess.user_id == User.id)
        .where(
            User.role == UserRole.MANAGER.value,
            User.is_active.is_(True),
            StaffBranchAccess.branch_id == branch_id,
        )
        .distinct()
    )
    candidates_result: Any = await session.execute(candidates_stmt)
    candidates: list[UUID] = list(candidates_result.scalars().all())

    if not candidates:
        return None

    counts_stmt: Any = (
        select(Lead.assigned_manager_id, func.count())
        .where(Lead.assigned_manager_id.in_(candidates), Lead.branch_id == branch_id)
        .group_by(Lead.assigned_manager_id)
    )
    counts_result: Any = await session.execute(counts_stmt)
    counts: dict[UUID, int] = {row[0]: int(row[1]) for row in counts_result.all()}

    return min(candidates, key=lambda manager_id: (counts.get(manager_id, 0), str(manager_id)))


async def ensure_lead_manager_user(session: AsyncSession, manager_id: UUID) -> User:
    """
    Проверяет, что назначенный пользователь — активный менеджер.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        manager_id: UUID менеджера.

    Returns:
        User: Активный менеджер.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не менеджер или неактивен.

    Notes:
        Используется созданием и назначением лида.

    Examples:
        >>> manager = await ensure_lead_manager_user(session, manager_id)
    """
    user: User | None = await get_user_by_id(session, manager_id)

    if user is None:
        raise NotFoundError()

    if user.role != UserRole.MANAGER.value:
        raise UnprocessableError("Пользователь не является менеджером.", code="user_not_manager")

    if not user.is_active:
        raise UnprocessableError("Менеджер неактивен.", code="user_inactive")

    return user


async def manager_has_branch_access(session: AsyncSession, manager_id: UUID, branch_id: UUID) -> bool:
    """
    Проверяет доступ менеджера к филиалу через `staff_branch_access`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        manager_id: UUID менеджера.
        branch_id: UUID филиала.

    Returns:
        bool: `True`, если запись доступа существует.

    Notes:
        Используется ручным назначением менеджера на лид филиала.

    Examples:
        >>> allowed = await manager_has_branch_access(session, manager_id, branch_id)
    """
    statement: Any = (
        select(StaffBranchAccess.id)
        .where(StaffBranchAccess.user_id == manager_id, StaffBranchAccess.branch_id == branch_id)
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def emit_lead_assigned(session: AsyncSession, lead: Lead) -> None:
    """
    Пишет событие `lead.assigned` в outbox.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead: Лид с назначенным менеджером.

    Notes:
        Payload содержит только идентификаторы и филиал, без ПД.

    Examples:
        >>> await emit_lead_assigned(session, lead)
    """
    await add_outbox_event(
        session,
        event_type=LEAD_ASSIGNED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "manager_id": str(lead.assigned_manager_id) if lead.assigned_manager_id is not None else None,
            "branch_id": str(lead.branch_id) if lead.branch_id is not None else None,
        },
    )


def validate_staff_lead_contact(payload: LeadCreateRequest) -> tuple[str, str | None, str | None]:
    """
    Проверяет имя и контакты создаваемого сотрудником лида.

    Args:
        payload: Данные нового лида.

    Returns:
        tuple[str, str | None, str | None]: Очищенное имя, телефон и email.

    Raises:
        UnprocessableError: Если имя пустое или нет ни телефона, ни email.

    Notes:
        Используется `create_staff_lead`.

    Examples:
        >>> name, phone, email = validate_staff_lead_contact(payload)
    """
    name: str = payload.name.strip()

    if not name:
        raise UnprocessableError("Имя заявителя обязательно.", code="invalid_lead_name")

    phone: str | None = normalize_lead_phone(payload.phone)
    email: str | None = normalize_lead_email(payload.email)

    if not phone and not email:
        raise UnprocessableError("Укажите телефон или email.", code="lead_contact_required")

    return name, phone, email


async def resolve_assigned_manager(
    session: AsyncSession,
    actor: User,
    payload: LeadCreateRequest,
    branch_id: UUID | None,
) -> UUID | None:
    """
    Определяет менеджера для создаваемого лида.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник, создающий лид.
        payload: Данные лида с возможным явным менеджером.
        branch_id: UUID филиала лида или `None`.

    Returns:
        UUID | None: UUID назначенного менеджера или `None`.

    Raises:
        NotFoundError: Если указанный менеджер не найден.
        UnprocessableError: Если пользователь не активный менеджер или без
            доступа к филиалу лида.

    Notes:
        Менеджер всегда назначает лид на себя; без явного менеджера и при
        заданном филиале выполняется round-robin.

    Examples:
        >>> manager_id = await resolve_assigned_manager(session, actor, payload, branch_id)
    """

    if actor.role == UserRole.MANAGER.value:
        return actor.id

    if payload.assigned_manager_id is not None:
        manager: User = await ensure_lead_manager_user(session, payload.assigned_manager_id)

        if branch_id is not None and not await manager_has_branch_access(session, manager.id, branch_id):
            raise UnprocessableError(
                "Менеджер не имеет доступа к филиалу лида.",
                code="manager_branch_access_required",
            )

        return manager.id

    if branch_id is not None:
        return await choose_round_robin_manager(session, branch_id)

    return None


async def create_staff_lead(
    session: AsyncSession,
    actor: User,
    payload: LeadCreateRequest,
) -> LeadResponse:
    """
    Создаёт лид сотрудником CRM с назначением менеджера.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или менеджер.
        payload: Данные лида.

    Returns:
        LeadResponse: Созданный лид.

    Raises:
        NotFoundError: Если курс или филиал недоступны.
        ForbiddenError: Если роль не может создавать лиды.
        UnprocessableError: Если имя пустое, нет контакта или назначенный
            пользователь не активный менеджер.

    Notes:
        Менеджер создаёт лид только на себя; если менеджер не указан и филиал
        задан, выполняется round-robin среди менеджеров филиала.

    Examples:
        >>> lead = await create_staff_lead(session, actor, payload)
    """
    name, phone, email = validate_staff_lead_contact(payload)

    if payload.course_id is not None:
        await get_course_or_404(session, payload.course_id)

    branch_id: UUID | None = payload.branch_id

    if branch_id is not None and actor.role != UserRole.ADMIN.value:
        await get_manageable_branch(session, actor, branch_id)

    assigned_manager_id: UUID | None = await resolve_assigned_manager(session, actor, payload, branch_id)
    lead: Lead = Lead(
        name=name,
        phone=encrypt_lead_phone(phone),
        email=email,
        source=payload.source.value,
        course_id=payload.course_id,
        branch_id=branch_id,
        status=LeadStatus.NEW.value,
        assigned_manager_id=assigned_manager_id,
        comment=payload.comment.strip() if payload.comment is not None else None,
        created_via=CreatedVia.WEB.value,
    )
    session.add(lead)
    await session.flush()
    await add_outbox_event(
        session,
        event_type=LEAD_CREATED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "branch_id": str(lead.branch_id) if lead.branch_id is not None else None,
            "source": lead.source,
        },
    )

    if lead.assigned_manager_id is not None:
        await emit_lead_assigned(session, lead)

    await session.commit()
    await session.refresh(lead)
    log_audit(
        AuditEvent.LEAD_CREATED,
        actor_id=actor.id,
        branch_id=lead.branch_id,
        entity_type="lead",
        entity_id=lead.id,
        details={"source": lead.source},
    )

    if lead.assigned_manager_id is not None:
        log_audit(
            AuditEvent.LEAD_ASSIGNED,
            actor_id=actor.id,
            branch_id=lead.branch_id,
            entity_type="lead",
            entity_id=lead.id,
            details={"manager_id": str(lead.assigned_manager_id)},
        )

    return build_lead_response(lead)


def ensure_manager_update_allowed(actor: User, updates: dict[str, Any]) -> None:
    """
    Проверяет допустимость полей при обновлении лида менеджером.

    Args:
        actor: Пользователь, изменяющий лид.
        updates: Подготовленные изменения полей.

    Raises:
        ForbiddenError: Если менеджер пытается изменить поля, кроме комментария
            и статуса воронки.

    Notes:
        Администратор и директор могут изменять все поля.

    Examples:
        >>> ensure_manager_update_allowed(actor, updates)
    """

    if actor.role != UserRole.MANAGER.value:
        return

    allowed_fields: set[str] = {"comment", "status"}

    if set(updates) - allowed_fields:
        raise ForbiddenError()


def resolve_update_lead_status(updates: dict[str, Any]) -> str | None:
    """
    Извлекает и проверяет новый статус лида из изменений.

    Args:
        updates: Подготовленные изменения полей.

    Returns:
        str | None: Строковый статус или `None`, если статус не меняется.

    Raises:
        UnprocessableError: Если передан статус `accepted`/`rejected`
            (`lead_decision_endpoint_required`).

    Notes:
        Принятие и отклонение выполняются отдельными действиями.

    Examples:
        >>> status = resolve_update_lead_status({"status": LeadStatus.CONTACTED})
        'contacted'
    """
    requested_status: Any = updates.get("status")

    if requested_status is None:
        return None

    status_value: str = str(requested_status.value if hasattr(requested_status, "value") else requested_status)

    if status_value in LEAD_DECISION_STATUSES:
        raise UnprocessableError(
            "Принятие и отклонение выполняются отдельными действиями.",
            code="lead_decision_endpoint_required",
        )

    return status_value


def apply_lead_contact_updates(lead: Lead, updates: dict[str, Any]) -> None:
    """
    Применяет изменения имени и контактов лида.

    Args:
        lead: Изменяемый лид.
        updates: Подготовленные изменения полей.

    Raises:
        UnprocessableError: Если имя пустое или оба контакта удалены
            (`lead_contact_required`).

    Notes:
        Телефон шифруется перед сохранением; email приводится к нижнему регистру.

    Examples:
        >>> apply_lead_contact_updates(lead, {"email": "new@example.com"})
    """

    if "name" in updates and updates["name"] is not None:
        cleaned_name: str = str(updates["name"]).strip()

        if not cleaned_name:
            raise UnprocessableError("Имя заявителя обязательно.", code="invalid_lead_name")

        lead.name = cleaned_name

    if "phone" in updates:
        lead.phone = encrypt_lead_phone(normalize_lead_phone(updates["phone"]))

    if "email" in updates:
        lead.email = normalize_lead_email(updates["email"])

    contacts_touched: bool = "phone" in updates or "email" in updates

    if contacts_touched and not lead.phone and not lead.email:
        raise UnprocessableError("Укажите телефон или email.", code="lead_contact_required")


async def apply_lead_reference_updates(
    session: AsyncSession,
    actor: User,
    lead: Lead,
    updates: dict[str, Any],
) -> None:
    """
    Применяет изменения курса и филиала лида с проверкой доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, изменяющий лид.
        lead: Изменяемый лид.
        updates: Подготовленные изменения полей.

    Raises:
        NotFoundError: Если новый курс не найден.
        ForbiddenError: Если нет `manage`-доступа к новому филиалу.

    Notes:
        Используется `update_lead`.

    Examples:
        >>> await apply_lead_reference_updates(session, actor, lead, updates)
    """

    if "course_id" in updates:
        if updates["course_id"] is not None:
            await get_course_or_404(session, updates["course_id"])

        lead.course_id = updates["course_id"]

    if "branch_id" in updates:
        if updates["branch_id"] is not None:
            await get_manageable_branch(session, actor, updates["branch_id"])

        lead.branch_id = updates["branch_id"]


def apply_lead_comment_update(lead: Lead, updates: dict[str, Any]) -> None:
    """
    Применяет изменение комментария лида.

    Args:
        lead: Изменяемый лид.
        updates: Подготовленные изменения полей.

    Notes:
        Пустая строка сохраняется как `None` после очистки.

    Examples:
        >>> apply_lead_comment_update(lead, {"comment": " Созвонились "})
    """

    if "comment" in updates:
        lead.comment = str(updates["comment"]).strip() if updates["comment"] is not None else None


async def apply_lead_status_update(session: AsyncSession, lead: Lead, new_status: str) -> None:
    """
    Меняет статус лида и пишет событие `lead.status_changed` при отличии.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead: Изменяемый лид.
        new_status: Новый строковый статус.

    Notes:
        Событие пишется в outbox с безопасным payload.

    Examples:
        >>> await apply_lead_status_update(session, lead, "contacted")
    """
    old_status: str = lead.status

    if new_status == old_status:
        return

    lead.status = new_status
    await add_outbox_event(
        session,
        event_type=LEAD_STATUS_CHANGED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "branch_id": str(lead.branch_id) if lead.branch_id is not None else None,
            "status_from": old_status,
            "status_to": new_status,
        },
    )


async def update_lead(
    session: AsyncSession,
    actor: User,
    lead_id: UUID,
    payload: LeadUpdateRequest,
) -> LeadResponse:
    """
    Частично обновляет лид в доступной области.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или назначенный менеджер.
        lead_id: UUID лида.
        payload: Изменяемые поля лида.

    Returns:
        LeadResponse: Обновлённый лид.

    Raises:
        NotFoundError: Если лид не видим пользователю.
        ForbiddenError: Если менеджер пытается менять чужие поля лида.
        UnprocessableError: Если статус требует решения через `/accept` или
            `/reject`, либо оба контакта удалены.

    Notes:
        При смене статуса пишется `lead.status_changed`; лид менеджера может
        менять только комментарий и статус воронки (без `accepted`/`rejected`).

    Examples:
        >>> lead = await update_lead(session, actor, lead_id, payload)
    """
    lead: Lead = await get_visible_lead(session, actor, lead_id)
    old_status: str = lead.status
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    ensure_manager_update_allowed(actor, updates)
    new_status: str | None = resolve_update_lead_status(updates)
    apply_lead_contact_updates(lead, updates)
    await apply_lead_reference_updates(session, actor, lead, updates)
    apply_lead_comment_update(lead, updates)

    if new_status is not None:
        await apply_lead_status_update(session, lead, new_status)

    await session.commit()
    await session.refresh(lead)

    if lead.status != old_status:
        log_audit(
            AuditEvent.LEAD_STATUS_CHANGED,
            actor_id=actor.id,
            branch_id=lead.branch_id,
            entity_type="lead",
            entity_id=lead.id,
            details={"status_from": old_status, "status_to": lead.status},
        )

    return build_lead_response(lead)


async def assign_lead(
    session: AsyncSession,
    actor: User,
    lead_id: UUID,
    payload: LeadAssignRequest,
) -> LeadResponse:
    """
    Назначает менеджера на лид вручную.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала лида.
        lead_id: UUID лида.
        payload: UUID назначаемого менеджера.

    Returns:
        LeadResponse: Обновлённый лид.

    Raises:
        NotFoundError: Если лид или менеджер не найдены.
        ConflictError: Если лид уже принят или отклонён.
        UnprocessableError: Если пользователь не активный менеджер или
            не имеет доступа к филиалу лида.

    Notes:
        При успехе пишется событие `lead.assigned`.

    Examples:
        >>> lead = await assign_lead(session, actor, lead_id, payload)
    """
    lead: Lead = await get_visible_lead(session, actor, lead_id)

    if lead.status in LEAD_CLOSED_STATUSES or lead.status == LEAD_STATUS_ACCEPTED:
        raise ConflictError("Нельзя переназначить принятый или закрытый лид.", code="lead_not_assignable")

    manager: User = await ensure_lead_manager_user(session, payload.manager_id)

    if lead.branch_id is not None and not await manager_has_branch_access(session, manager.id, lead.branch_id):
        raise UnprocessableError(
            "Менеджер не имеет доступа к филиалу лида.",
            code="manager_branch_access_required",
        )

    lead.assigned_manager_id = manager.id
    await emit_lead_assigned(session, lead)
    await session.commit()
    await session.refresh(lead)
    log_audit(
        AuditEvent.LEAD_ASSIGNED,
        actor_id=actor.id,
        branch_id=lead.branch_id,
        entity_type="lead",
        entity_id=lead.id,
        details={"manager_id": str(manager.id)},
    )

    return build_lead_response(lead)


async def reject_lead(
    session: AsyncSession,
    actor: User,
    lead_id: UUID,
    payload: LeadRejectRequest,
) -> LeadResponse:
    """
    Отклоняет лид.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор, директор или назначенный менеджер.
        lead_id: UUID лида.
        payload: Необязательная причина отклонения.

    Returns:
        LeadResponse: Отклонённый лид.

    Raises:
        NotFoundError: Если лид не видим пользователю.
        ConflictError: Если лид уже принят или находится в закрытом статусе
            (`lead_not_rejectable`).

    Notes:
        Причина сохраняется в комментарии; пишется `lead.status_changed`.

    Examples:
        >>> lead = await reject_lead(session, actor, lead_id, payload)
    """
    lead: Lead = await get_visible_lead(session, actor, lead_id)

    if lead.status == LEAD_STATUS_ACCEPTED:
        raise ConflictError("Лид уже принят.", code="lead_already_accepted")

    if lead.status in LEAD_CLOSED_STATUSES:
        raise ConflictError("Лид уже отклонён или потерян.", code="lead_not_rejectable")

    old_status: str = lead.status

    if payload.reason is not None and payload.reason.strip():
        lead.comment = payload.reason.strip()

    lead.status = LEAD_STATUS_REJECTED
    await add_outbox_event(
        session,
        event_type=LEAD_STATUS_CHANGED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "branch_id": str(lead.branch_id) if lead.branch_id is not None else None,
            "status_from": old_status,
            "status_to": LEAD_STATUS_REJECTED,
        },
    )
    await session.commit()
    await session.refresh(lead)
    log_audit(
        AuditEvent.LEAD_STATUS_CHANGED,
        actor_id=actor.id,
        branch_id=lead.branch_id,
        entity_type="lead",
        entity_id=lead.id,
        details={"status_from": old_status, "status_to": LEAD_STATUS_REJECTED},
    )

    return build_lead_response(lead)


async def anonymize_expired_leads(session: AsyncSession, now: datetime | None = None) -> int:
    """
    Обезличивает отклонённые и потерянные лиды старше срока хранения.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        now: Необязательный текущий момент UTC.

    Returns:
        int: Количество обезличенных лидов.

    Notes:
        Срок хранения задаётся `LEAD_RETENTION_DAYS`; обезличиваются лиды
        в статусах `rejected`/`lost` с `anonymized_at IS NULL`, у которых
        `updated_at` старше срока. Очищаются имя, телефон, email и комментарий.

    Examples:
        >>> count = await anonymize_expired_leads(session)
    """
    moment: datetime = now if now is not None else datetime.now(UTC)
    cutoff: datetime = moment - timedelta(days=settings.lead_retention_days)
    statement: Any = select(Lead).where(
        Lead.status.in_(tuple(LEAD_CLOSED_STATUSES)),
        Lead.anonymized_at.is_(None),
        Lead.updated_at <= cutoff,
    )
    result: Any = await session.execute(statement)
    leads: list[Lead] = list(result.scalars().all())

    for lead in leads:
        lead.name = LEAD_ANONYMIZED_NAME
        lead.phone = None
        lead.email = None
        lead.comment = None
        lead.anonymized_at = moment

    if leads:
        await session.commit()

    return len(leads)


__all__ = [
    "anonymize_expired_leads",
    "apply_lead_comment_update",
    "apply_lead_contact_updates",
    "apply_lead_filters",
    "apply_lead_reference_updates",
    "apply_lead_status_update",
    "assign_lead",
    "build_lead_response",
    "choose_round_robin_manager",
    "create_staff_lead",
    "emit_lead_assigned",
    "ensure_lead_manager_user",
    "ensure_manager_update_allowed",
    "get_lead_or_404",
    "get_visible_lead",
    "list_leads",
    "manager_has_branch_access",
    "reject_lead",
    "resolve_assigned_manager",
    "resolve_update_lead_status",
    "update_lead",
    "validate_staff_lead_contact",
]
