"""
Создаёт таблицу manager_rules.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "421e27e2f496"
down_revision: str | None = "ebfda70ea2a9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу manager_rules со всеми ограничениями и индексами.
    """
    op.create_table(
        "manager_rules",
        sa.Column("manager_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("fixed_per_accepted_minor", sa.BigInteger(), server_default=sa.text("0"), nullable=False),
        sa.Column("percent_first_payment_bp", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("retention_bonus_minor", sa.BigInteger(), server_default=sa.text("0"), nullable=False),
        sa.Column("retention_months", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("fixed_per_accepted_minor >= 0", name="fixed_non_negative"),
        sa.CheckConstraint("percent_first_payment_bp BETWEEN 0 AND 10000", name="percent_range_valid"),
        sa.CheckConstraint("retention_bonus_minor >= 0", name="retention_bonus_non_negative"),
        sa.CheckConstraint("retention_months >= 0", name="retention_months_non_negative"),
        sa.CheckConstraint("valid_to IS NULL OR valid_to > valid_from", name="valid_window_valid"),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_manager_rules_branch_id_branches"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["manager_id"], ["users.id"], name=op.f("fk_manager_rules_manager_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_manager_rules")),
    )
    op.create_index(op.f("ix_manager_rules_branch_id"), "manager_rules", ["branch_id"], unique=False)
    op.create_index(op.f("ix_manager_rules_manager_id"), "manager_rules", ["manager_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу manager_rules.
    """
    op.drop_table("manager_rules")
