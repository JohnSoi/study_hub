"""
Создаёт таблицу payroll_periods.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a5adfcd1efc3"
down_revision: str | None = "421e27e2f496"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу payroll_periods со всеми ограничениями и индексами.
    """
    op.create_table(
        "payroll_periods",
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("period", sa.String(length=7), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'open'"), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_by", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'", name="period_format_valid"),
        sa.CheckConstraint("status IN ('open', 'closed', 'paid')", name="status_valid"),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_payroll_periods_branch_id_branches"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["closed_by"], ["users.id"], name=op.f("fk_payroll_periods_closed_by_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payroll_periods")),
        sa.UniqueConstraint("branch_id", "period", name="uq_payroll_periods_branch_period"),
    )
    op.create_index(op.f("ix_payroll_periods_branch_id"), "payroll_periods", ["branch_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу payroll_periods.
    """
    op.drop_table("payroll_periods")
