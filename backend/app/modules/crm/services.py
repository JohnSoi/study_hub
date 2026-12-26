"""
Сервисы модуля crm: создание лидов из публичной формы.
"""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditActorType, AuditEvent, CreatedVia, UnprocessableError, encrypt_field, log_audit
from app.modules.notifications import add_outbox_event

from .consts import LEAD_CREATED_EVENT_TYPE
from .lead_services import choose_round_robin_manager, emit_lead_assigned
from .models import Lead
from .types import LeadSource, LeadStatus


def _audit_site_lead_creation(lead: Lead) -> None:
    """Пишет безопасные события создания и назначения лида с сайта."""

    log_audit(
        AuditEvent.LEAD_CREATED,
        actor_type=AuditActorType.SYSTEM,
        branch_id=lead.branch_id,
        entity_type="lead",
        entity_id=lead.id,
        details={"source": lead.source},
    )

    if lead.assigned_manager_id is not None:
        log_audit(
            AuditEvent.LEAD_ASSIGNED,
            actor_type=AuditActorType.SYSTEM,
            branch_id=lead.branch_id,
            entity_type="lead",
            entity_id=lead.id,
            details={"manager_id": str(lead.assigned_manager_id)},
        )


async def create_site_lead(
    session: AsyncSession,
    *,
    name: str,
    phone: str | None,
    email: str | None,
    course_id: UUID | None,
    branch_id: UUID | None,
    comment: str | None,
) -> Lead:
    """
    Создаёт лид из публичной заявки с шифрованием телефона.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        name: Имя заявителя.
        phone: Телефон или `None`.
        email: Email или `None`.
        course_id: Необязательный UUID интересующего курса.
        branch_id: Необязательный UUID филиала.
        comment: Необязательный комментарий.

    Returns:
        Lead: Созданный лид со статусом `new`.

    Raises:
        UnprocessableError: Если имя пустое или не указан ни телефон, ни email.

    Notes:
        Телефон сохраняется только в зашифрованном виде (Fernet); аккаунт
        студента при создании лида не создаётся.

    Examples:
        >>> lead = await create_site_lead(
        ...     session,
        ...     name="Иван",
        ...     phone="+79001234567",
        ...     email=None,
        ...     course_id=None,
        ...     branch_id=None,
        ...     comment=None,
        ... )
    """
    cleaned_name: str = name.strip()
    cleaned_phone: str | None = phone.strip() if phone is not None else None
    cleaned_email: str | None = email.strip().lower() if email is not None else None

    if not cleaned_name:
        raise UnprocessableError("Имя заявителя обязательно.", code="invalid_lead_name")

    if not cleaned_phone and not cleaned_email:
        raise UnprocessableError("Укажите телефон или email.", code="lead_contact_required")

    encrypted_phone: str | None = encrypt_field(cleaned_phone) if cleaned_phone else None
    lead: Lead = Lead(
        name=cleaned_name,
        phone=encrypted_phone,
        email=cleaned_email,
        source=LeadSource.SITE.value,
        course_id=course_id,
        branch_id=branch_id,
        status=LeadStatus.NEW.value,
        comment=comment,
        created_via=CreatedVia.WEB.value,
    )
    session.add(lead)
    await session.flush()

    if branch_id is not None:
        manager_id = await choose_round_robin_manager(session, branch_id)

        if manager_id is not None:
            lead.assigned_manager_id = manager_id
            await emit_lead_assigned(session, lead)

    await add_outbox_event(
        session,
        event_type=LEAD_CREATED_EVENT_TYPE,
        payload={
            "lead_id": str(lead.id),
            "branch_id": str(branch_id) if branch_id is not None else None,
            "source": lead.source,
        },
    )
    await session.commit()
    await session.refresh(lead)
    _audit_site_lead_creation(lead)

    return lead


__all__ = ["create_site_lead"]
