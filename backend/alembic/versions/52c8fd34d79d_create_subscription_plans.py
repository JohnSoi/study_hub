"""
Создаёт таблицу subscription_plans.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "52c8fd34d79d"
down_revision: str | None = "54b920a65572"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу subscription_plans со всеми ограничениями и индексами.
    """
    op.create_table(
        "subscription_plans",
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("lessons_count", sa.Integer(), nullable=False),
        sa.Column("price_minor", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        sa.CheckConstraint("lessons_count > 0", name="lessons_count_positive"),
        sa.CheckConstraint("price_minor >= 0", name="price_non_negative"),
        sa.CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to > valid_from", name="valid_window_valid"
        ),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_subscription_plans_branch_id_branches"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_subscription_plans_course_id_courses"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_subscription_plans")),
    )
    op.create_index(op.f("ix_subscription_plans_branch_id"), "subscription_plans", ["branch_id"], unique=False)
    op.create_index(op.f("ix_subscription_plans_course_id"), "subscription_plans", ["course_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу subscription_plans.
    """
    op.drop_table("subscription_plans")
