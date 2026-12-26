"""
Сервисы счетов, платежей и возвратов модуля billing.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    UnprocessableError,
    UserRole,
    log_audit,
    record_payment,
)
from app.modules.catalog import SubscriptionPlan, get_course_or_404
from app.modules.compensation import accrue_manager_first_payment, reverse_first_payment_accruals
from app.modules.crm import Lead
from app.modules.groups import GuardianLink, GuardianLinkStatus
from app.modules.identity import User
from app.modules.notifications import add_outbox_event
from app.modules.organization import get_manageable_branch

from .access import (
    ensure_finance_branch_access,
    get_invoice_or_404,
    get_payment_by_key,
    get_plan_or_404,
    get_student_user_or_404,
)
from .consts import (
    INVOICE_CANCELLED_STATUS,
    INVOICE_ISSUED_EVENT_TYPE,
    INVOICE_PAID_STATUS,
    INVOICE_REFUNDED_STATUS,
    INVOICE_UNPAID_STATUS,
    LEDGER_REFUND,
    PAYMENT_RECEIVED_EVENT_TYPE,
    SUBSCRIPTION_ACTIVE_STATUS,
    SUBSCRIPTION_CANCELLED_STATUS,
)
from .models import Invoice, Payment, Subscription, SubscriptionLedger
from .schemas import InvoiceCreateRequest, InvoiceResponse, PaymentCreateRequest, PaymentResponse
from .types import InvoiceStatus, PaymentMethod
from .utils import (
    build_auto_payment_idempotency_key,
    build_payment_idempotency_key,
    normalize_billing_utc,
    normalize_payment_idempotency_key,
)


async def sum_invoice_payments(session: AsyncSession, invoice_id: UUID) -> int:
    """
    Считает сумму всех платежей по счёту.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice_id: UUID счёта.

    Returns:
        int: Суммарная сумма платежей в минорных единицах.

    Notes:
        Учитывает и положительные платежи, и отрицательные возвраты.

    Examples:
        >>> total = await sum_invoice_payments(session, invoice_id)
    """
    statement: Any = select(func.coalesce(func.sum(Payment.amount_minor), 0)).where(Payment.invoice_id == invoice_id)
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def build_invoice_response(session: AsyncSession, invoice: Invoice) -> InvoiceResponse:
    """
    Собирает DTO счёта с суммой внесённых платежей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice: ORM-модель счёта.

    Returns:
        InvoiceResponse: Представление счёта.

    Notes:
        `paid_amount_minor` считается по всем платежам счёта.

    Examples:
        >>> response = await build_invoice_response(session, invoice)
    """
    paid_total: int = await sum_invoice_payments(session, invoice.id)

    return InvoiceResponse(
        id=invoice.id,
        student_id=invoice.student_id,
        subscription_plan_id=invoice.subscription_plan_id,
        branch_id=invoice.branch_id,
        amount_minor=invoice.amount_minor,
        currency=invoice.currency,
        status=InvoiceStatus(invoice.status),
        paid_amount_minor=paid_total,
        due_at=invoice.due_at,
        issued_at=invoice.issued_at,
        paid_at=invoice.paid_at,
        created_by=invoice.created_by,
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
    )


async def filter_invoices_for_actor(
    session: AsyncSession,
    actor: User,
    *,
    student_id: UUID | None,
    branch_id: UUID | None,
    status: InvoiceStatus | None,
) -> list[Invoice]:
    """
    Возвращает счета согласно области видимости роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: Необязательный фильтр по студенту.
        branch_id: Необязательный фильтр по филиалу.
        status: Необязательный фильтр по статусу счёта.

    Returns:
        list[Invoice]: Счета в порядке убывания времени выставления.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Админ/директор видят видимые филиалы; менеджер — студентов своих лидов;
        студент — свои счета; родитель — счета подопечных.

    Examples:
        >>> invoices = await filter_invoices_for_actor(session, actor, student_id=None, branch_id=None, status=None)
    """
    statement: Any = select(Invoice)
    scope = await _resolve_invoice_scope(session, actor, student_id, branch_id, statement)
    statement = scope
    filter_student: UUID | None = student_id

    if actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value} and branch_id is not None:
        await ensure_finance_branch_access(session, actor, branch_id)

    if student_id is not None and actor.role not in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        statement = statement.where(Invoice.student_id == student_id)

    if branch_id is not None:
        statement = statement.where(Invoice.branch_id == branch_id)

    if status is not None:
        statement = statement.where(Invoice.status == status.value)

    if filter_student is not None and actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        statement = statement.where(Invoice.student_id == filter_student)

    statement = statement.order_by(Invoice.issued_at.desc())
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def _resolve_invoice_scope(
    session: AsyncSession,
    actor: User,
    student_id: UUID | None,
    branch_id: UUID | None,
    statement: Any,
) -> Any:
    """Ограничивает выборку счетов областью видимости роли пользователя."""
    _ = (student_id, branch_id)

    if actor.role == UserRole.ADMIN.value and actor.has_all_branches:
        return statement

    if actor.role in {UserRole.ADMIN.value, UserRole.DIRECTOR.value}:
        from app.modules.organization import resolve_visible_branches

        scope = await resolve_visible_branches(session, actor)
        return statement.where(Invoice.branch_id.in_(scope.visible))

    if actor.role == UserRole.MANAGER.value:
        lead_stmt: Any = select(Lead.student_id).where(
            Lead.assigned_manager_id == actor.id,
            Lead.student_id.is_not(None),
        )
        lead_result: Any = await session.execute(lead_stmt)
        student_ids: set[UUID] = {sid for sid in lead_result.scalars().all() if sid is not None}
        return statement.where(Invoice.student_id.in_(student_ids))

    if actor.role == UserRole.STUDENT.value:
        return statement.where(Invoice.student_id == actor.id)

    if actor.role == UserRole.PARENT.value:
        ward_stmt: Any = select(GuardianLink.student_id).where(
            GuardianLink.guardian_id == actor.id,
            GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
        )
        ward_result: Any = await session.execute(ward_stmt)
        ward_ids: set[UUID] = set(ward_result.scalars().all())
        return statement.where(Invoice.student_id.in_(ward_ids))

    return statement.where(Invoice.id.is_(None))


async def list_invoices(
    session: AsyncSession,
    actor: User,
    *,
    student_id: UUID | None = None,
    branch_id: UUID | None = None,
    status: InvoiceStatus | None = None,
) -> list[InvoiceResponse]:
    """
    Возвращает счета, доступные пользователю.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: Необязательный фильтр по студенту.
        branch_id: Необязательный фильтр по филиалу.
        status: Необязательный фильтр по статусу.

    Returns:
        list[InvoiceResponse]: Доступные счета с суммами оплат.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Используется списком счетов и фильтрами кабинета.

    Examples:
        >>> invoices = await list_invoices(session, actor)
    """
    invoices: list[Invoice] = await filter_invoices_for_actor(
        session,
        actor,
        student_id=student_id,
        branch_id=branch_id,
        status=status,
    )

    return [await build_invoice_response(session, invoice) for invoice in invoices]


async def create_invoice(
    session: AsyncSession,
    actor: User,
    payload: InvoiceCreateRequest,
) -> InvoiceResponse:
    """
    Выставляет счёт студенту по тарифу курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала тарифа.
        payload: Студент, тариф и срок оплаты.

    Returns:
        InvoiceResponse: Созданный счёт.

    Raises:
        NotFoundError: Если тариф, филиал или студент не найдены.
        ForbiddenError: Если нет `manage`-доступа к филиалу тарифа.
        UnprocessableError: Если студент неактивен/не является студентом.
        ConflictError: Если тариф неактивен.

    Notes:
        Сумма и валюта берутся из тарифа; в outbox пишется `invoice.issued`.

    Examples:
        >>> invoice = await create_invoice(session, actor, payload)
    """
    plan: SubscriptionPlan = await get_plan_or_404(session, payload.subscription_plan_id)
    await get_manageable_branch(session, actor, plan.branch_id)

    if not plan.is_active:
        raise ConflictError("Тариф неактивен.", code="subscription_plan_inactive")

    student = await get_student_user_or_404(session, payload.student_id)
    invoice: Invoice = Invoice(
        student_id=student.id,
        subscription_plan_id=plan.id,
        branch_id=plan.branch_id,
        amount_minor=plan.price_minor,
        currency=plan.currency,
        status=INVOICE_UNPAID_STATUS,
        due_at=normalize_billing_utc(payload.due_at),
        created_by=actor.id,
    )
    session.add(invoice)
    await session.flush()
    await add_outbox_event(
        session,
        event_type=INVOICE_ISSUED_EVENT_TYPE,
        payload={
            "invoice_id": str(invoice.id),
            "student_id": str(student.id),
            "branch_id": str(invoice.branch_id),
            "amount_minor": invoice.amount_minor,
            "currency": invoice.currency,
        },
    )
    await session.commit()
    await session.refresh(invoice)
    log_audit(
        AuditEvent.INVOICE_ISSUED,
        actor_id=actor.id,
        branch_id=invoice.branch_id,
        entity_type="invoice",
        entity_id=invoice.id,
        details={
            "student_id": str(student.id),
            "subscription_plan_id": str(plan.id),
            "amount_minor": invoice.amount_minor,
            "currency": invoice.currency,
        },
    )

    return await build_invoice_response(session, invoice)


async def cancel_invoice(
    session: AsyncSession,
    actor: User,
    invoice_id: UUID,
) -> InvoiceResponse:
    """
    Отменяет неоплаченный счёт.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала счёта.
        invoice_id: UUID счёта.

    Returns:
        InvoiceResponse: Отменённый счёт.

    Raises:
        NotFoundError: Если счёт не найден или филиал не виден.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        ConflictError: Если счёт уже оплачен, отменён или возвращён.

    Notes:
        Отменённый счёт нельзя оплачивать.

    Examples:
        >>> invoice = await cancel_invoice(session, actor, invoice_id)
    """
    invoice: Invoice = await get_invoice_or_404(session, invoice_id)
    await get_manageable_branch(session, actor, invoice.branch_id)

    if invoice.status != INVOICE_UNPAID_STATUS:
        raise ConflictError("Отменить можно только неоплаченный счёт.", code="invoice_not_cancellable")

    invoice.status = INVOICE_CANCELLED_STATUS
    await session.commit()
    await session.refresh(invoice)
    log_audit(
        AuditEvent.INVOICE_CANCELLED,
        actor_id=actor.id,
        branch_id=invoice.branch_id,
        entity_type="invoice",
        entity_id=invoice.id,
    )

    return await build_invoice_response(session, invoice)


def build_payment_response(payment: Payment, invoice_status: str) -> PaymentResponse:
    """
    Собирает DTO платежа с текущим статусом счёта.

    Args:
        payment: ORM-модель платежа.
        invoice_status: Текущий статус счёта.

    Returns:
        PaymentResponse: Представление платежа.

    Notes:
        Ключ идемпотентности наружу не отдаётся.

    Examples:
        >>> response = build_payment_response(payment, "paid")
    """
    return PaymentResponse(
        id=payment.id,
        invoice_id=payment.invoice_id,
        amount_minor=payment.amount_minor,
        currency=payment.currency,
        method=PaymentMethod(payment.method),
        paid_at=payment.paid_at,
        recorded_by=payment.recorded_by,
        invoice_status=InvoiceStatus(invoice_status),
        created_at=payment.created_at,
    )


def ensure_invoice_accepts_payment(invoice: Invoice, amount_minor: int) -> None:
    """
    Проверяет допустимость платежа по статусу счёта и знаку суммы.

    Args:
        invoice: Счёт.
        amount_minor: Сумма платежа.

    Raises:
        ConflictError: Если счёт отменён/возвращён или уже оплачен для
            положительного платежа.
        UnprocessableError: Если для неоплаченного счёта сумма отрицательная.

    Notes:
        Отрицательная сумма допустима только для оплаченного счёта (возврат).

    Examples:
        >>> ensure_invoice_accepts_payment(invoice, invoice.amount_minor)
    """

    if invoice.status in {INVOICE_CANCELLED_STATUS, INVOICE_REFUNDED_STATUS}:
        raise ConflictError("Счёт отменён или возвращён.", code="invoice_not_payable")

    if invoice.status == INVOICE_UNPAID_STATUS and amount_minor <= 0:
        raise UnprocessableError("Сумма платежа должна быть положительной.", code="invalid_payment_amount")

    if invoice.status == INVOICE_PAID_STATUS and amount_minor > 0:
        raise ConflictError("Счёт уже оплачен.", code="invoice_already_paid")


async def create_subscription_for_invoice(session: AsyncSession, invoice: Invoice) -> Subscription:
    """
    Создаёт абонемент после полной оплаты счёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice: Полностью оплаченный счёт.

    Returns:
        Subscription: Созданный активный абонемент (без коммита).

    Notes:
        Количество занятий берётся из тарифа счёта; абонемент привязан
        к студенту и курсу, а не к филиалу.

    Examples:
        >>> subscription = await create_subscription_for_invoice(session, invoice)
    """
    plan: SubscriptionPlan = await get_plan_or_404(session, invoice.subscription_plan_id)
    subscription: Subscription = Subscription(
        student_id=invoice.student_id,
        course_id=plan.course_id,
        lessons_total=plan.lessons_count,
        lessons_used=0,
        valid_until=None,
        status=SUBSCRIPTION_ACTIVE_STATUS,
    )
    session.add(subscription)
    await session.flush()

    return subscription


async def apply_invoice_refund_effects(session: AsyncSession, invoice: Invoice, actor_id: UUID | None) -> None:
    """
    Применяет последствия полного возврата оплаченного счёта.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice: Возвращённый счёт.
        actor_id: UUID сотрудника, оформившего возврат.

    Notes:
        Отменяет последний активный абонемент студента на курс тарифа;
        если по нему были списания, пишет `refund` в журнал с отрицательным
        `lessons_delta`, обнуляя использованные занятия. Выполняет `flush`.

    Examples:
        >>> await apply_invoice_refund_effects(session, invoice, actor.id)
    """
    plan: SubscriptionPlan = await get_plan_or_404(session, invoice.subscription_plan_id)
    await get_course_or_404(session, plan.course_id)
    statement: Any = (
        select(Subscription)
        .where(
            Subscription.student_id == invoice.student_id,
            Subscription.course_id == plan.course_id,
            Subscription.status.in_((SUBSCRIPTION_ACTIVE_STATUS, "exhausted")),
        )
        .order_by(Subscription.created_at.desc())
        .limit(1)
    )
    result: Any = await session.execute(statement)
    subscription: Subscription | None = result.scalar_one_or_none()

    if subscription is None:
        return

    if subscription.lessons_used > 0:
        ledger: SubscriptionLedger = SubscriptionLedger(
            subscription_id=subscription.id,
            type=LEDGER_REFUND,
            lessons_delta=-subscription.lessons_used,
            reference=f"invoice:{invoice.id}",
            created_by=actor_id,
        )
        session.add(ledger)
        subscription.lessons_used = 0

    subscription.status = SUBSCRIPTION_CANCELLED_STATUS
    await session.flush()


async def apply_positive_payment_effects(
    session: AsyncSession,
    invoice: Invoice,
    payment: Payment,
) -> None:
    """
    Применяет последствия положительного платежа по счёту.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice: Счёт.
        payment: Созданный платёж.

    Notes:
        При покрытии суммы счёта переводит его в `paid` и создаёт абонемент;
        пишет `payment.received` в outbox. Выполняет `flush`.

    Examples:
        >>> await apply_positive_payment_effects(session, invoice, payment)
    """
    total_paid: int = await sum_invoice_payments(session, invoice.id)

    if total_paid >= invoice.amount_minor:
        invoice.status = INVOICE_PAID_STATUS
        invoice.paid_at = datetime.now(UTC)
        await create_subscription_for_invoice(session, invoice)
    else:
        invoice.status = INVOICE_UNPAID_STATUS

    await add_outbox_event(
        session,
        event_type=PAYMENT_RECEIVED_EVENT_TYPE,
        payload={
            "invoice_id": str(invoice.id),
            "payment_id": str(payment.id),
            "student_id": str(invoice.student_id),
            "branch_id": str(invoice.branch_id),
            "amount_minor": payment.amount_minor,
            "currency": payment.currency,
        },
    )
    positive_count_stmt: Any = (
        select(func.count())
        .select_from(Payment)
        .where(
            Payment.invoice_id == invoice.id,
            Payment.amount_minor > 0,
        )
    )
    positive_count_result: Any = await session.execute(positive_count_stmt)

    if int(positive_count_result.scalar_one()) == 1:
        await accrue_manager_first_payment(
            session,
            payment_id=payment.id,
            student_id=invoice.student_id,
            branch_id=invoice.branch_id,
            amount_minor=payment.amount_minor,
            currency=payment.currency,
        )

    await session.flush()


async def apply_negative_payment_effects(
    session: AsyncSession,
    invoice: Invoice,
    payment: Payment,
    actor_id: UUID,
) -> None:
    """
    Применяет последствия отрицательного платежа (возврата).

    Args:
        session: Асинхронная сессия SQLAlchemy.
        invoice: Счёт.
        payment: Созданный отрицательный платёж.
        actor_id: UUID сотрудника, оформившего возврат.

    Raises:
        UnprocessableError: Если возврат превышает внесённую сумму
            (`refund_exceeds_paid`).

    Notes:
        Частичный возврат оставляет счёт оплаченным; полный возврат переводит
        его в `refunded` и применяет эффекты возврата к абонементу.

    Examples:
        >>> await apply_negative_payment_effects(session, invoice, payment, actor.id)
    """
    total_paid: int = await sum_invoice_payments(session, invoice.id)

    if total_paid < 0:
        raise UnprocessableError("Возврат превышает внесённую сумму.", code="refund_exceeds_paid")

    if total_paid == 0:
        invoice.status = INVOICE_REFUNDED_STATUS
        invoice.paid_at = None
        await apply_invoice_refund_effects(session, invoice, actor_id)
    else:
        invoice.status = INVOICE_PAID_STATUS

    await add_outbox_event(
        session,
        event_type=PAYMENT_RECEIVED_EVENT_TYPE,
        payload={
            "invoice_id": str(invoice.id),
            "payment_id": str(payment.id),
            "student_id": str(invoice.student_id),
            "branch_id": str(invoice.branch_id),
            "amount_minor": payment.amount_minor,
            "currency": payment.currency,
        },
    )
    payment_ids_stmt: Any = select(Payment.id).where(Payment.invoice_id == invoice.id)
    payment_ids_result: Any = await session.execute(payment_ids_stmt)
    payment_ids: list[UUID] = list(payment_ids_result.scalars().all())
    await reverse_first_payment_accruals(session, payment_ids, actor_id)
    await session.flush()


async def find_existing_idempotent_payment(
    session: AsyncSession,
    actor: User,
    normalized_header: str | None,
) -> PaymentResponse | None:
    """
    Возвращает ранее записанный платёж по ключу идемпотентности.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник, записывающий платёж.
        normalized_header: Очищенный заголовок `Idempotency-Key` или `None`.

    Returns:
        PaymentResponse | None: Существующий платёж или `None`.

    Raises:
        NotFoundError: Если счёт существующего платежа не найден.

    Notes:
        Ключ хранится как `payment:{actor_id}:{sha256}`; повтор запроса не
        создаёт второй платёж.

    Examples:
        >>> cached = await find_existing_idempotent_payment(session, actor, "pay-1")
    """

    if normalized_header is None:
        return None

    key: str = build_payment_idempotency_key(actor.id, normalized_header)
    existing: Payment | None = await get_payment_by_key(session, key)

    if existing is None:
        return None

    invoice: Invoice = await get_invoice_or_404(session, existing.invoice_id)

    return build_payment_response(existing, invoice.status)


async def record_invoice_payment(
    session: AsyncSession,
    actor: User,
    invoice_id: UUID,
    payload: PaymentCreateRequest,
    idempotency_key: str | None,
) -> PaymentResponse:
    """
    Записывает платёж или возврат по счёту с идемпотентностью.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала счёта.
        invoice_id: UUID счёта.
        payload: Сумма, способ и время платежа.
        idempotency_key: Необязательный заголовок `Idempotency-Key`.

    Returns:
        PaymentResponse: Записанный платеж с текущим статусом счёта.

    Raises:
        NotFoundError: Если счёт не найден или филиал не виден.
        ForbiddenError: Если нет `manage`-доступа к филиалу счёта.
        ConflictError: Если счёт отменён/возвращён, уже оплачен для
            положительного платежа (`invoice_already_paid`).
        UnprocessableError: Если сумма некорректна или возврат превышает
            оплату (`refund_exceeds_paid`).

    Notes:
        Положительный платёж при покрытии суммы счёта создаёт абонемент;
        отрицательный платёж оформляет возврат (полный — `refunded`).

    Examples:
        >>> payment = await record_invoice_payment(session, actor, invoice_id, payload, "pay-1")
    """
    normalized_header: str | None = normalize_payment_idempotency_key(idempotency_key)
    cached: PaymentResponse | None = await find_existing_idempotent_payment(session, actor, normalized_header)

    if cached is not None:
        return cached

    invoice: Invoice = await get_invoice_or_404(session, invoice_id)
    await get_manageable_branch(session, actor, invoice.branch_id)
    ensure_invoice_accepts_payment(invoice, payload.amount_minor)
    stored_key: str = (
        build_payment_idempotency_key(actor.id, normalized_header)
        if normalized_header is not None
        else build_auto_payment_idempotency_key(actor.id)
    )
    now: datetime = normalize_billing_utc(payload.paid_at) if payload.paid_at is not None else datetime.now(UTC)
    payment: Payment = Payment(
        invoice_id=invoice.id,
        amount_minor=payload.amount_minor,
        currency=invoice.currency,
        method=payload.method.value,
        paid_at=now,
        recorded_by=actor.id,
        idempotency_key=stored_key,
    )
    session.add(payment)
    await session.flush()

    if payload.amount_minor > 0:
        await apply_positive_payment_effects(session, invoice, payment)
    else:
        await apply_negative_payment_effects(session, invoice, payment, actor.id)

    await session.commit()
    await session.refresh(payment)
    await session.refresh(invoice)
    record_payment(payload.method.value)
    log_audit(
        AuditEvent.PAYMENT_RECORDED,
        actor_id=actor.id,
        branch_id=invoice.branch_id,
        entity_type="payment",
        entity_id=payment.id,
        details={
            "invoice_id": str(invoice.id),
            "method": payment.method,
            "amount_minor": payment.amount_minor,
            "currency": payment.currency,
        },
    )

    return build_payment_response(payment, invoice.status)


__all__ = [
    "apply_invoice_refund_effects",
    "apply_negative_payment_effects",
    "apply_positive_payment_effects",
    "build_invoice_response",
    "build_payment_response",
    "cancel_invoice",
    "create_invoice",
    "create_subscription_for_invoice",
    "ensure_invoice_accepts_payment",
    "filter_invoices_for_actor",
    "find_existing_idempotent_payment",
    "list_invoices",
    "record_invoice_payment",
    "sum_invoice_payments",
]
