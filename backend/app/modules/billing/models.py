"""
ORM-модели счетов, платежей, абонементов и журнала списаний.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.billing.types import (
    InvoiceStatus,
    LedgerEntryType,
    PaymentMethod,
    SubscriptionStatus,
)


class Invoice(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Счёт студенту за тариф курса в филиале.

    Attributes:
        student_id: UUID студента.
        subscription_plan_id: UUID тарифа.
        branch_id: UUID филиала.
        amount_minor: Сумма в минорных единицах валюты.
        currency: Код валюты ISO 4217.
        status: Статус счёта (unpaid/paid/cancelled/refunded).
        due_at: Срок сдачи задания или оплаты счёта (UTC).
        issued_at: Время выставления счёта (UTC).
        paid_at: Время оплаты (UTC).
        created_by: UUID пользователя, создавшего запись.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Сумма и валюта фиксируются в счёте и не меняются при изменении тарифа.
        Статус `paid` выставляется при полной оплате платежами.

    Examples:
        >>> Invoice.__tablename__
        'invoices'
    """

    __tablename__ = "invoices"

    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    subscription_plan_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscription_plans.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    amount_minor: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'unpaid'"))
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(build_enum_check("status", InvoiceStatus), name="status_valid"),
        CheckConstraint("amount_minor >= 0", name="amount_non_negative"),
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
    )


class Payment(UUIDPrimaryKeyMixin, Base):
    """
    Платёж по счёту, фиксируемый сотрудником.

    Attributes:
        invoice_id: UUID счёта.
        amount_minor: Сумма в минорных единицах валюты.
        currency: Код валюты ISO 4217.
        method: Способ платежа (cash/card_terminal/bank_transfer/other).
        paid_at: Время оплаты (UTC).
        recorded_by: UUID сотрудника, зафиксировавшего платёж.
        idempotency_key: Ключ идемпотентности платежа.
        created_at: Время создания записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        `idempotency_key` уникален для защиты от повторной записи платежа;
        возврат оформляется платежом с отрицательной суммой.

    Examples:
        >>> Payment.__tablename__
        'payments'
    """

    __tablename__ = "payments"

    invoice_id: Mapped[UUID] = mapped_column(
        ForeignKey("invoices.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    amount_minor: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    method: Mapped[str] = mapped_column(String(24), nullable=False)
    paid_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    recorded_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_payments_idempotency_key"),
        CheckConstraint(build_enum_check("method", PaymentMethod), name="method_valid"),
        CheckConstraint("amount_minor <> 0", name="amount_non_zero"),
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
    )


class Subscription(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Абонемент студента на курс с балансом занятий.

    Attributes:
        student_id: UUID студента.
        course_id: UUID курса.
        lessons_total: Общее количество занятий в абонементе.
        lessons_used: Использованный баланс занятий абонемента.
        valid_until: Срок действия абонемента (UTC).
        status: Статус абонемента.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Привязан к студенту и курсу, а не к филиалу, поэтому переживает
        перевод между филиалами. Источник истины по списаниям — журнал.

    Examples:
        >>> Subscription.__tablename__
        'subscriptions'
    """

    __tablename__ = "subscriptions"

    student_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    lessons_total: Mapped[int] = mapped_column(Integer, nullable=False)
    lessons_used: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'active'"))

    __table_args__ = (
        CheckConstraint("lessons_total > 0", name="lessons_total_positive"),
        CheckConstraint("lessons_used >= 0", name="lessons_used_non_negative"),
        CheckConstraint("lessons_used <= lessons_total", name="lessons_used_within_total"),
        CheckConstraint(build_enum_check("status", SubscriptionStatus), name="status_valid"),
    )


class SubscriptionLedger(UUIDPrimaryKeyMixin, Base):
    """
    Append-only журнал списаний и компенсаций по абонементу.

    Attributes:
        subscription_id: UUID абонемента.
        type: Тип записи журнала списаний.
        lessons_delta: Изменение баланса занятий абонемента.
        reference: Ссылка на связанную сущность (например, attendance).
        created_by: UUID пользователя, создавшего запись.
        created_at: Время создания записи (UTC).
        id: Первичный ключ записи (UUID).

    Notes:
        Отрицательный `lessons_delta` списывает занятие, положительный —
        возвращает/компенсирует. Запись `attendance_charge` с одним и тем же
        `reference` не может быть создана дважды.

    Examples:
        >>> SubscriptionLedger.__tablename__
        'subscription_ledger'
    """

    __tablename__ = "subscription_ledger"

    subscription_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscriptions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    type: Mapped[str] = mapped_column(String(24), nullable=False)
    lessons_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        CheckConstraint(build_enum_check("type", LedgerEntryType), name="type_valid"),
        CheckConstraint("lessons_delta <> 0", name="lessons_delta_non_zero"),
        Index(
            "uq_subscription_ledger_charge_reference",
            "reference",
            unique=True,
            postgresql_where=text("type = 'attendance_charge' AND reference IS NOT NULL"),
        ),
    )


__all__ = ["Invoice", "Payment", "Subscription", "SubscriptionLedger"]
