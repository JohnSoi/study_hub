"""
Создаёт таблицу quizzes.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a5dd2b30e427"
down_revision: str | None = "423e7389a74d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу quizzes со всеми ограничениями и индексами.
    """
    op.create_table(
        "quizzes",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("plan_item_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("time_limit_minutes", sa.Integer(), nullable=True),
        sa.Column("max_attempts", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("passing_score", sa.SmallInteger(), server_default=sa.text("60"), nullable=False),
        sa.Column("shuffle_questions", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("available_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("available_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_via", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("created_via IN ('web', 'api', 'mcp', 'cli', 'system')", name="created_via_valid"),
        sa.CheckConstraint("status IN ('draft', 'published', 'archived')", name="status_valid"),
        sa.CheckConstraint(
            "available_until IS NULL OR available_from IS NULL OR available_until > available_from",
            name="available_window_valid",
        ),
        sa.CheckConstraint("max_attempts > 0", name="max_attempts_positive"),
        sa.CheckConstraint("passing_score BETWEEN 0 AND 100", name="passing_score_range_valid"),
        sa.CheckConstraint("time_limit_minutes IS NULL OR time_limit_minutes > 0", name="time_limit_positive"),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users.id"], name=op.f("fk_quizzes_created_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_quizzes_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["plan_item_id"],
            ["course_plan_items.id"],
            name=op.f("fk_quizzes_plan_item_id_course_plan_items"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_quizzes")),
    )
    op.create_index(op.f("ix_quizzes_group_id"), "quizzes", ["group_id"], unique=False)
    op.create_index(op.f("ix_quizzes_plan_item_id"), "quizzes", ["plan_item_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу quizzes.
    """
    op.drop_table("quizzes")
