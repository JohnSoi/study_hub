"""
Создаёт таблицу subscription_ledger.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "17f6c66f311c"
down_revision: str | None = "0e3b21a54e67"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу subscription_ledger со всеми ограничениями и индексами.
    """
    op.create_table(
        "subscription_ledger",
        sa.Column("subscription_id", sa.Uuid(), nullable=False),
        sa.Column("type", sa.String(length=24), nullable=False),
        sa.Column("lessons_delta", sa.Integer(), nullable=False),
        sa.Column("reference", sa.String(length=255), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("type IN ('attendance_charge', 'refund', 'adjustment', 'transfer_out')", name="type_valid"),
        sa.CheckConstraint("lessons_delta <> 0", name="lessons_delta_non_zero"),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users.id"], name=op.f("fk_subscription_ledger_created_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["subscription_id"],
            ["subscriptions.id"],
            name=op.f("fk_subscription_ledger_subscription_id_subscriptions"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_subscription_ledger")),
    )
    op.create_index(
        op.f("ix_subscription_ledger_subscription_id"), "subscription_ledger", ["subscription_id"], unique=False
    )
    op.create_index(
        "uq_subscription_ledger_charge_reference",
        "subscription_ledger",
        ["reference"],
        unique=True,
        postgresql_where=sa.text("type = 'attendance_charge' AND reference IS NOT NULL"),
    )


def downgrade() -> None:
    """
    Удаляет таблицу subscription_ledger.
    """
    op.drop_table("subscription_ledger")
