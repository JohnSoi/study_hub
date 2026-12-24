"""
Создаёт таблицу assignments.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "ba4062a22c05"
down_revision: str | None = "501df852ec8a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу assignments со всеми ограничениями и индексами.
    """
    op.create_table(
        "assignments",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("plan_item_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("max_score", sa.Integer(), server_default=sa.text("100"), nullable=False),
        sa.Column("allow_late", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_via", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("created_via IN ('web', 'api', 'mcp', 'cli', 'system')", name="created_via_valid"),
        sa.CheckConstraint("max_score > 0", name="max_score_positive"),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users.id"], name=op.f("fk_assignments_created_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_assignments_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["plan_item_id"],
            ["course_plan_items.id"],
            name=op.f("fk_assignments_plan_item_id_course_plan_items"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_assignments")),
    )
    op.create_index(op.f("ix_assignments_group_id"), "assignments", ["group_id"], unique=False)
    op.create_index(op.f("ix_assignments_plan_item_id"), "assignments", ["plan_item_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу assignments.
    """
    op.drop_table("assignments")
