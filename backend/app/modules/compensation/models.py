"""
ORM-модели ставок преподавателей, менеджерских правил, периодов и начислений.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base, TimestampMixin, UUIDPrimaryKeyMixin, build_enum_check
from app.modules.compensation.types import (
    AccrualSourceType,
    AccrualStatus,
    PayrollPeriodStatus,
    RecipientType,
)


class TeacherRate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Ставка преподавателя за занятие — для курса или базовая.

    Attributes:
        teacher_id: UUID преподавателя.
        course_id: UUID курса.
        amount_minor: Сумма в минорных единицах валюты.
        currency: Код валюты ISO 4217.
        valid_from: Начало срока действия.
        valid_to: Окончание срока действия (NULL — бессрочно).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Приоритет выбора: ставка для конкретного курса, затем базовая ставка
        с `course_id IS NULL`. Сумма хранится в минорных единицах.

    Examples:
        >>> TeacherRate.__tablename__
        'teacher_rates'
    """

    __tablename__ = "teacher_rates"

    teacher_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    course_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    amount_minor: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("amount_minor >= 0", name="amount_non_negative"),
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        CheckConstraint("valid_to IS NULL OR valid_to > valid_from", name="valid_window_valid"),
    )


class ManagerRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Комбинированное правило оплаты менеджера филиала.

    Attributes:
        manager_id: UUID менеджера.
        branch_id: UUID филиала.
        fixed_per_accepted_minor: Фикс менеджера за принятого студента.
        percent_first_payment_bp: Процент первого платежа в базисных пунктах.
        retention_bonus_minor: Бонус менеджеру за удержание студента.
        retention_months: Срок удержания студента для бонуса (мес.).
        valid_from: Начало срока действия.
        valid_to: Окончание срока действия (NULL — бессрочно).
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Фикс за принятого студента, процент от первого платежа в базисных
        пунктах и бонус за удержание через `retention_months`.

    Examples:
        >>> ManagerRule.__tablename__
        'manager_rules'
    """

    __tablename__ = "manager_rules"

    manager_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    fixed_per_accepted_minor: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("0"))
    percent_first_payment_bp: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    retention_bonus_minor: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("0"))
    retention_months: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("fixed_per_accepted_minor >= 0", name="fixed_non_negative"),
        CheckConstraint("percent_first_payment_bp BETWEEN 0 AND 10000", name="percent_range_valid"),
        CheckConstraint("retention_bonus_minor >= 0", name="retention_bonus_non_negative"),
        CheckConstraint("retention_months >= 0", name="retention_months_non_negative"),
        CheckConstraint("valid_to IS NULL OR valid_to > valid_from", name="valid_window_valid"),
    )


class PayrollPeriod(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Месячный выплатной период филиала.

    Attributes:
        branch_id: UUID филиала.
        period: Выплатной период в формате YYYY-MM.
        status: Статус выплатного периода.
        closed_at: Время закрытия выплатного периода (UTC).
        closed_by: UUID пользователя, закрывшего период.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        После закрытия периода начисления в нём не изменяются; исправления
        оформляются отдельными корректирующими записями.

    Examples:
        >>> PayrollPeriod.__tablename__
        'payroll_periods'
    """

    __tablename__ = "payroll_periods"

    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'open'"))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint("branch_id", "period", name="uq_payroll_periods_branch_period"),
        CheckConstraint(build_enum_check("status", PayrollPeriodStatus), name="status_valid"),
        CheckConstraint("period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'", name="period_format_valid"),
    )


class PayrollAccrual(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Начисление преподавателю или менеджеру по источнику.

    Attributes:
        recipient_id: UUID получателя начисления.
        recipient_type: Тип получателя начисления (teacher/manager).
        branch_id: UUID филиала.
        source_type: Тип источника начисления.
        source_id: UUID сущности-источника начисления.
        amount_minor: Сумма в минорных единицах валюты.
        currency: Код валюты ISO 4217.
        status: Статус начисления.
        payroll_period_id: UUID выплатного периода.
        id: Первичный ключ записи (UUID).
        created_at: Время создания записи (UTC).
        updated_at: Время последнего изменения записи (UTC).

    Notes:
        Сумма хранится в минорных единицах; возврат платежа сторнирует
        связанное начисление статусом `reversed`.

    Examples:
        >>> PayrollAccrual.__tablename__
        'payroll_accruals'
    """

    __tablename__ = "payroll_accruals"

    recipient_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    recipient_type: Mapped[str] = mapped_column(String(16), nullable=False)
    branch_id: Mapped[UUID] = mapped_column(
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    source_type: Mapped[str] = mapped_column(String(24), nullable=False)
    source_id: Mapped[UUID] = mapped_column(nullable=False)
    amount_minor: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'accrued'"))
    payroll_period_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("payroll_periods.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    __table_args__ = (
        CheckConstraint(build_enum_check("recipient_type", RecipientType), name="recipient_type_valid"),
        CheckConstraint(build_enum_check("source_type", AccrualSourceType), name="source_type_valid"),
        CheckConstraint("amount_minor <> 0", name="amount_non_zero"),
        CheckConstraint(build_enum_check("status", AccrualStatus), name="status_valid"),
        CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
    )


__all__ = ["ManagerRule", "PayrollAccrual", "PayrollPeriod", "TeacherRate"]
