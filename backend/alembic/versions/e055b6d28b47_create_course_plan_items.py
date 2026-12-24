"""
Создаёт таблицу course_plan_items.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "e055b6d28b47"
down_revision: str | None = "dd6e541039b0"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу course_plan_items со всеми ограничениями и индексами.
    """
    op.create_table(
        "course_plan_items",
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("planned_minutes", sa.Integer(), nullable=True),
        sa.Column(
            "materials", postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("planned_minutes IS NULL OR planned_minutes > 0", name="planned_minutes_positive"),
        sa.CheckConstraint("position >= 1", name="position_positive"),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_course_plan_items_course_id_courses"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_course_plan_items")),
        sa.UniqueConstraint("course_id", "position", name="uq_course_plan_items_course_position"),
    )
    op.create_index(op.f("ix_course_plan_items_course_id"), "course_plan_items", ["course_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу course_plan_items.
    """
    op.drop_table("course_plan_items")
