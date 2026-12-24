"""
Создаёт таблицу groups.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "c76b1b68c1f5"
down_revision: str | None = "52c8fd34d79d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу groups со всеми ограничениями и индексами.
    """
    op.create_table(
        "groups",
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("rate_coefficient", sa.Numeric(precision=5, scale=2), server_default=sa.text("1.00"), nullable=False),
        sa.Column("plan_version", sa.Integer(), nullable=True),
        sa.Column("academic_head_id", sa.Uuid(), nullable=True),
        sa.Column("is_public", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("cancellation_reason", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("status IN ('draft', 'recruiting', 'active', 'finished', 'cancelled')", name="status_valid"),
        sa.CheckConstraint("capacity > 0", name="capacity_positive"),
        sa.CheckConstraint("end_date IS NULL OR end_date >= start_date", name="date_order_valid"),
        sa.CheckConstraint("rate_coefficient > 0", name="rate_coefficient_positive"),
        sa.ForeignKeyConstraint(
            ["academic_head_id"], ["users.id"], name=op.f("fk_groups_academic_head_id_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_groups_branch_id_branches"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_groups_course_id_courses"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_groups")),
    )
    op.create_index(op.f("ix_groups_academic_head_id"), "groups", ["academic_head_id"], unique=False)
    op.create_index(op.f("ix_groups_branch_id"), "groups", ["branch_id"], unique=False)
    op.create_index(op.f("ix_groups_course_id"), "groups", ["course_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу groups.
    """
    op.drop_table("groups")
