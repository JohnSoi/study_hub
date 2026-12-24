"""
Создаёт таблицу payroll_accruals.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "bb79f907c70e"
down_revision: str | None = "a5adfcd1efc3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу payroll_accruals со всеми ограничениями и индексами.
    """
    op.create_table(
        "payroll_accruals",
        sa.Column("recipient_id", sa.Uuid(), nullable=False),
        sa.Column("recipient_type", sa.String(length=16), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("source_type", sa.String(length=24), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("amount_minor", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'accrued'"), nullable=False),
        sa.Column("payroll_period_id", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("recipient_type IN ('teacher', 'manager')", name="recipient_type_valid"),
        sa.CheckConstraint(
            "source_type IN ('lesson', 'accepted_lead', 'first_payment', 'retention', 'adjustment')",
            name="source_type_valid",
        ),
        sa.CheckConstraint("status IN ('accrued', 'approved', 'paid', 'reversed')", name="status_valid"),
        sa.CheckConstraint("amount_minor <> 0", name="amount_non_zero"),
        sa.CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_payroll_accruals_branch_id_branches"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["payroll_period_id"],
            ["payroll_periods.id"],
            name=op.f("fk_payroll_accruals_payroll_period_id_payroll_periods"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["recipient_id"], ["users.id"], name=op.f("fk_payroll_accruals_recipient_id_users"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payroll_accruals")),
    )
    op.create_index(op.f("ix_payroll_accruals_branch_id"), "payroll_accruals", ["branch_id"], unique=False)
    op.create_index(
        op.f("ix_payroll_accruals_payroll_period_id"), "payroll_accruals", ["payroll_period_id"], unique=False
    )
    op.create_index(op.f("ix_payroll_accruals_recipient_id"), "payroll_accruals", ["recipient_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу payroll_accruals.
    """
    op.drop_table("payroll_accruals")
