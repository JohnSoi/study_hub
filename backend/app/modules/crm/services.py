"""
Сервисы модуля crm: создание лидов из публичной формы.
"""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import CreatedVia, UnprocessableError, encrypt_field

from .models import Lead
from .types import LeadSource, LeadStatus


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
    await session.commit()
    await session.refresh(lead)

    return lead


__all__ = ["create_site_lead"]
