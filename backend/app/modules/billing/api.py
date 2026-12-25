"""
HTTP-эндпоинты модуля billing: счета, платежи, абонементы, журнал и долги.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import DEBT_REPORT_ROLES, FINANCE_READ_ROLES, FINANCE_WRITE_ROLES
from .debt_services import get_debts_report
from .invoice_services import cancel_invoice, create_invoice, list_invoices, record_invoice_payment
from .schemas import (
    BranchDebtResponse,
    InvoiceCreateRequest,
    InvoiceResponse,
    LedgerEntryResponse,
    PaymentCreateRequest,
    PaymentResponse,
    SubscriptionAdjustRequest,
    SubscriptionResponse,
)
from .subscription_services import adjust_subscription, list_student_ledger, list_student_subscriptions
from .types import InvoiceStatus

router: APIRouter = APIRouter(tags=["billing"])


@router.get("/invoices", response_model=list[InvoiceResponse], summary="Список счетов")
async def get_invoices(
    student_id: UUID | None = Query(default=None),
    branch_id: UUID | None = Query(default=None),
    invoice_status: InvoiceStatus | None = Query(default=None, alias="status"),
    current_user: User = Depends(require_auth("billing:read", roles=FINANCE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[InvoiceResponse]:
    """
    Возвращает счета, доступные пользователю, с фильтрами.

    Args:
        student_id: Необязательный фильтр по студенту.
        branch_id: Необязательный фильтр по филиалу.
        invoice_status: Необязательный фильтр по статусу счёта.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[InvoiceResponse]: Доступные счета с суммами оплат.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Админ/директор видят видимые филиалы, менеджер — студентов своих лидов,
        студент — свои счета, родитель — счета подопечных.

    Examples:
        >>> response = client.get("/api/v1/invoices", headers=headers)
    """
    return await list_invoices(
        session,
        current_user,
        student_id=student_id,
        branch_id=branch_id,
        status=invoice_status,
    )


@router.post(
    "/invoices",
    response_model=InvoiceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Выставление счёта",
)
async def post_invoice(
    payload: InvoiceCreateRequest,
    current_user: User = Depends(require_auth("billing:write", roles=FINANCE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> InvoiceResponse:
    """
    Выставляет счёт студенту по тарифу курса.

    Args:
        payload: Студент, тариф и срок оплаты.
        current_user: Администратор или директор филиала тарифа.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        InvoiceResponse: Созданный счёт.

    Raises:
        NotFoundError: Если тариф, филиал или студент не найдены.
        ForbiddenError: Если нет `manage`-доступа к филиалу тарифа.
        UnprocessableError: Если студент неактивен/не является студентом.
        ConflictError: Если тариф неактивен.

    Notes:
        Сумма и валюта берутся из тарифа; пишется событие `invoice.issued`.

    Examples:
        >>> response = client.post("/api/v1/invoices", json={...}, headers=director_headers)
    """
    return await create_invoice(session, current_user, payload)


@router.post(
    "/invoices/{invoice_id}/cancel",
    response_model=InvoiceResponse,
    summary="Отмена счёта",
)
async def post_cancel_invoice(
    invoice_id: UUID,
    current_user: User = Depends(require_auth("billing:write", roles=FINANCE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> InvoiceResponse:
    """
    Отменяет неоплаченный счёт.

    Args:
        invoice_id: UUID счёта.
        current_user: Администратор или директор филиала счёта.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        InvoiceResponse: Отменённый счёт.

    Raises:
        NotFoundError: Если счёт не найден или филиал не виден.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        ConflictError: Если счёт уже оплачен, отменён или возвращён.

    Notes:
        Отменённый счёт нельзя оплачивать.

    Examples:
        >>> response = client.post(f"/api/v1/invoices/{invoice_id}/cancel", headers=headers)
    """
    return await cancel_invoice(session, current_user, invoice_id)


@router.post(
    "/invoices/{invoice_id}/payments",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Фиксация платежа по счёту",
)
async def post_invoice_payment(
    invoice_id: UUID,
    payload: PaymentCreateRequest,
    current_user: User = Depends(require_auth("billing:write", roles=FINANCE_WRITE_ROLES)),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    session: AsyncSession = Depends(get_db_session),
) -> PaymentResponse:
    """
    Записывает платёж или возврат по счёту.

    Args:
        invoice_id: UUID счёта.
        payload: Сумма, способ и время платежа.
        current_user: Администратор или директор филиала счёта.
        idempotency_key: Необязательный заголовок `Idempotency-Key`.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PaymentResponse: Записанный платёж с текущим статусом счёта.

    Raises:
        NotFoundError: Если счёт не найден или филиал не виден.
        ForbiddenError: Если нет `manage`-доступа к филиалу счёта.
        ConflictError: Если счёт отменён/возвращён или уже оплачен для
            положительного платежа (`invoice_already_paid`).
        UnprocessableError: Если сумма некорректна или возврат превышает
            оплату (`refund_exceeds_paid`).

    Notes:
        Повтор с тем же `Idempotency-Key` возвращает прежний платёж без дубля;
        полная оплата создаёт абонемент, полный возврат переводит счёт в
        `refunded`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/invoices/{invoice_id}/payments",
        ...     json={"amount_minor": 500000, "method": "card_terminal"},
        ...     headers={**headers, "Idempotency-Key": "pay-1"},
        ... )
    """
    return await record_invoice_payment(session, current_user, invoice_id, payload, idempotency_key)


@router.get(
    "/students/{student_id}/subscriptions",
    response_model=list[SubscriptionResponse],
    summary="Абонементы студента",
)
async def get_student_subscriptions(
    student_id: UUID,
    current_user: User = Depends(require_auth("billing:read", roles=FINANCE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[SubscriptionResponse]:
    """
    Возвращает абонементы студента с проверкой доступа.

    Args:
        student_id: UUID студента.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[SubscriptionResponse]: Абонементы студента от новых к старым.

    Raises:
        NotFoundError: Если студент недоступен пользователю.
        UnprocessableError: Если цель не активный студент.

    Notes:
        Доступ имеют админ/директор, менеджер своих лидов, студент и родитель.

    Examples:
        >>> response = client.get(f"/api/v1/students/{student_id}/subscriptions", headers=headers)
    """
    return await list_student_subscriptions(session, current_user, student_id)


@router.get(
    "/students/{student_id}/ledger",
    response_model=list[LedgerEntryResponse],
    summary="Журнал списаний студента",
)
async def get_student_ledger(
    student_id: UUID,
    subscription_id: UUID | None = Query(default=None),
    current_user: User = Depends(require_auth("billing:read", roles=FINANCE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[LedgerEntryResponse]:
    """
    Возвращает append-only журнал списаний по абонементам студента.

    Args:
        student_id: UUID студента.
        subscription_id: Необязательный фильтр по абонементу.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[LedgerEntryResponse]: Записи журнала от новых к старым.

    Raises:
        NotFoundError: Если студент недоступен пользователю.
        UnprocessableError: Если цель не активный студент.

    Notes:
        Записи журнала не изменяются; исправления создают компенсирующие записи.

    Examples:
        >>> response = client.get(f"/api/v1/students/{student_id}/ledger", headers=headers)
    """
    return await list_student_ledger(session, current_user, student_id, subscription_id=subscription_id)


@router.post(
    "/subscriptions/{subscription_id}/adjust",
    response_model=SubscriptionResponse,
    summary="Корректировка абонемента",
)
async def post_adjust_subscription(
    subscription_id: UUID,
    payload: SubscriptionAdjustRequest,
    current_user: User = Depends(require_auth("billing:write", roles=FINANCE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> SubscriptionResponse:
    """
    Вручную корректирует использованные занятия абонемента.

    Args:
        subscription_id: UUID абонемента.
        payload: Изменение использованных занятий и причина.
        current_user: Администратор или директор, видящий студента.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        SubscriptionResponse: Обновлённый абонемент.

    Raises:
        NotFoundError: Если абонемент или студент недоступны.
        ConflictError: Если абонемент отменён или истёк (`subscription_not_adjustable`).
        UnprocessableError: Если итоговое значение вне `0..lessons_total`.

    Notes:
        Создаёт запись `adjustment` в журнале и обновляет статус абонемента.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/subscriptions/{subscription_id}/adjust",
        ...     json={"lessons_delta": -1, "reason": "Компенсация"},
        ...     headers=headers,
        ... )
    """
    return await adjust_subscription(session, current_user, subscription_id, payload)


@router.get(
    "/reports/debts",
    response_model=list[BranchDebtResponse],
    summary="Отчёт по долгам",
)
async def get_debts(
    branch_id: UUID | None = Query(default=None),
    current_user: User = Depends(require_auth("billing:read", roles=DEBT_REPORT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[BranchDebtResponse]:
    """
    Возвращает отчёт по долгам видимых филиалов.

    Args:
        branch_id: Необязательный UUID филиала для фильтра.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[BranchDebtResponse]: Сводки по филиалам в алфавитном порядке.

    Raises:
        NotFoundError: Если указанный филиал не виден пользователю.

    Notes:
        Учитывает просроченные неоплаченные счета и (при feature-флаге филиала
        `debt_on_uncharged_attendance`) посещения без списания с абонемента.

    Examples:
        >>> response = client.get("/api/v1/reports/debts", headers=director_headers)
    """
    return await get_debts_report(session, current_user, branch_id=branch_id)


__all__ = ["router"]
