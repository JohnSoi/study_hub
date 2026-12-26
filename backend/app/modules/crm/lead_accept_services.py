"""
Сервисы принятия лида модуля crm: студент, зачисление и счёт.
"""

import secrets
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    log_audit,
)
from app.modules.catalog import SubscriptionPlan
from app.modules.compensation import accrue_manager_accepted_lead
from app.modules.groups import Group, GroupEnrollRequest, enroll_student_in_group, get_group_or_404
from app.modules.identity import User, create_user_account, get_user_by_email
from app.modules.notifications import add_outbox_event

from .consts import (
    LEAD_CLOSED_STATUSES,
    LEAD_DEFAULT_DUE_DAYS,
    LEAD_STATUS_ACCEPTED,
    LEAD_STATUS_CHANGED_EVENT_TYPE,
)
from .lead_services import build_lead_response, get_visible_lead
from .models import Lead
from .schemas import LeadAcceptRequest, LeadAcceptResponse
from .utils import normalize_lead_email


async def resolve_accept_student(
    session: AsyncSession,
    lead: Lead,
    payload: LeadAcceptRequest,
) -> tuple[User, str | None]:
    """
    Находит или создаёт аккаунт студента для принятия лида.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead: Принимаемый лид.
        payload: Данные принятия (email/пароль).

    Returns:
        tuple[User, str | None]: Студент и временный пароль, если аккаунт создан
        с автоматически сгенерированным паролем.

    Raises:
        ConflictError: Если email уже занят не студентом или занят при создании.
        UnprocessableError: Если для нового аккаунта не указан email или пароль
            не прошёл валидацию.

    Notes:
        Если у лида уже есть email существующего активного студента, аккаунт
        переиспользуется; иначе создаётся новый студент.

    Examples:
        >>> student, temp_password = await resolve_accept_student(session, lead, payload)
    """
    email: str | None = normalize_lead_email(lead.email) or normalize_lead_email(payload.email)

    if email is not None:
        existing: User | None = await get_user_by_email(session, email)

        if existing is not None:
            if existing.role != UserRole.STUDENT.value:
                raise ConflictError("Email уже занят другим пользователем.", code="student_email_in_use")

            return existing, None

    if email is None:
        raise UnprocessableError("Для создания аккаунта студента нужен email.", code="student_email_required")

    generated: bool = payload.password is None
    raw_password: str = payload.password if payload.password is not None else secrets.token_urlsafe(18)
    student: User = await create_user_account(
        session,
        email=email,
        password=raw_password,
        full_name=lead.name,
        role=UserRole.STUDENT,
    )

    return student, (raw_password if generated else None)


async def select_accept_subscription_plan(
    session: AsyncSession,
    group: Group,
    payload: LeadAcceptRequest,
) -> SubscriptionPlan:
    """
    Выбирает тариф для счёта принимаемого лида.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа зачисления.
        payload: Данные принятия лида.

    Returns:
        SubscriptionPlan: Активный тариф курса и филиала группы.

    Raises:
        NotFoundError: Если указанный тариф не найден.
        ConflictError: Если тариф неактивен.
        UnprocessableError: Если тариф не подходит группе или активного тарифа нет.

    Notes:
        При отсутствии `subscription_plan_id` берётся первый активный тариф
        курса в филиале группы.

    Examples:
        >>> plan = await select_accept_subscription_plan(session, group, payload)
    """

    if payload.subscription_plan_id is not None:
        statement: Any = select(SubscriptionPlan).where(SubscriptionPlan.id == payload.subscription_plan_id)
        result: Any = await session.execute(statement)
        plan: SubscriptionPlan | None = result.scalar_one_or_none()

        if plan is None:
            raise NotFoundError()

        if plan.course_id != group.course_id or plan.branch_id != group.branch_id:
            raise UnprocessableError("Тариф не относится к курсу и филиалу группы.", code="plan_group_mismatch")

        if not plan.is_active:
            raise ConflictError("Тариф неактивен.", code="subscription_plan_inactive")

        return plan

    auto_stmt: Any = (
        select(SubscriptionPlan)
        .where(
            SubscriptionPlan.course_id == group.course_id,
            SubscriptionPlan.branch_id == group.branch_id,
            SubscriptionPlan.is_active.is_(True),
        )
        .order_by(SubscriptionPlan.created_at)
        .limit(1)
    )
    auto_result: Any = await session.execute(auto_stmt)
    auto_plan: SubscriptionPlan | None = auto_result.scalar_one_or_none()

    if auto_plan is None:
        raise UnprocessableError(
            "Для выставления счёта нужен активный тариф курса в филиале группы.",
            code="subscription_plan_required",
        )

    return auto_plan


def validate_lead_group_match(lead: Lead, group: Group) -> None:
    """
    Проверяет соответствие группы филиалу и курсу лида.

    Args:
        lead: Принимаемый лид.
        group: Группа зачисления.

    Raises:
        UnprocessableError: Если группа другого филиала (`lead_group_branch_mismatch`)
            или другого курса (`lead_group_course_mismatch`).

    Notes:
        Сравнение выполняется только если у лида заполнены соответствующие поля.

    Examples:
        >>> validate_lead_group_match(lead, group)
    """

    if lead.branch_id is not None and group.branch_id != lead.branch_id:
        raise UnprocessableError("Группа относится к другому филиалу лида.", code="lead_group_branch_mismatch")

    if lead.course_id is not None and group.course_id != lead.course_id:
        raise UnprocessableError("Группа относится к другому курсу лида.", code="lead_group_course_mismatch")


async def accept_lead(
    session: AsyncSession,
    actor: User,
    lead_id: UUID,
    payload: LeadAcceptRequest,
) -> LeadAcceptResponse:
    """
    Принимает лид: создаёт студента, зачисляет в группу и выставляет счёт.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала группы.
        lead_id: UUID лида.
        payload: Группа, необязательные тариф, срок оплаты и данные аккаунта.

    Returns:
        LeadAcceptResponse: Обновлённый лид, студент, группа, счёт и временный пароль.

    Raises:
        NotFoundError: Если лид, группа или тариф не найдены.
        ForbiddenError: Если роль не может принимать лиды или нет доступа
            к филиалу группы.
        ConflictError: Если лид уже принят/закрыт, группа не открыта для набора
            или заполнена, либо email занят.
        UnprocessableError: Если не задан email/тариф, группа не соответствует
            лиду или пароль некорректен.

    Notes:
        Создаёт фикс менеджеру (`accepted_lead` при активном правиле),
        пишет `lead.status_changed`; при создании аккаунта без пароля
        генерирует временный пароль и возвращает его один раз.

    Examples:
        >>> result = await accept_lead(session, actor, lead_id, payload)
    """
    lead: Lead = await get_visible_lead(session, actor, lead_id)

    if lead.status == LEAD_STATUS_ACCEPTED:
        raise ConflictError("Лид уже принят.", code="lead_already_accepted")

    if lead.status in LEAD_CLOSED_STATUSES:
        raise ConflictError("Отклонённый или потерянный лид нельзя принять.", code="lead_not_acceptable")

    group: Group = await get_group_or_404(session, payload.group_id)
    validate_lead_group_match(lead, group)
    plan: SubscriptionPlan = await select_accept_subscription_plan(session, group, payload)
    student, temporary_password = await resolve_accept_student(session, lead, payload)
    await enroll_student_in_group(
        session,
        actor,
        group,
        GroupEnrollRequest(student_id=student.id),
    )
    from app.modules.billing import InvoiceCreateRequest, create_invoice

    due_at: datetime = (
        payload.due_at if payload.due_at is not None else datetime.now(UTC) + timedelta(days=LEAD_DEFAULT_DUE_DAYS)
    )
    invoice = await create_invoice(
        session,
        actor,
        InvoiceCreateRequest(student_id=student.id, subscription_plan_id=plan.id, due_at=due_at),
    )
    old_status: str = lead.status
    lead.status = LEAD_STATUS_ACCEPTED
    lead.student_id = student.id
    lead.group_id = group.id

    if lead.branch_id is None:
        lead.branch_id = group.branch_id

    if lead.course_id is None:
        lead.course_id = group.course_id

    await accrue_manager_accepted_lead(
        session,
        lead_id=lead.id,
        manager_id=lead.assigned_manager_id,
        branch_id=group.branch_id,
    )
    await add_outbox_event(
        session,
        event_type=LEAD_STATUS_CHANGED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "branch_id": str(lead.branch_id) if lead.branch_id is not None else None,
            "status_from": old_status,
            "status_to": LEAD_STATUS_ACCEPTED,
        },
    )
    await session.commit()
    await session.refresh(lead)
    log_audit(
        AuditEvent.LEAD_STATUS_CHANGED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lead",
        entity_id=lead.id,
        details={
            "status_from": old_status,
            "status_to": LEAD_STATUS_ACCEPTED,
            "student_id": str(student.id),
            "group_id": str(group.id),
            "invoice_id": str(invoice.id),
        },
    )

    return LeadAcceptResponse(
        lead=build_lead_response(lead),
        student_id=student.id,
        group_id=group.id,
        invoice_id=invoice.id,
        temporary_password=temporary_password,
    )


__all__ = [
    "accept_lead",
    "resolve_accept_student",
    "select_accept_subscription_plan",
    "validate_lead_group_match",
]
