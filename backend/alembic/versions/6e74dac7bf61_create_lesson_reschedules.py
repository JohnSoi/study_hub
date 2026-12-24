"""
Создаёт таблицу lesson_reschedules.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "6e74dac7bf61"
down_revision: str | None = "489676d3a396"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу lesson_reschedules со всеми ограничениями и индексами.
    """
    op.create_table(
        "lesson_reschedules",
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("old_starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("old_ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("new_starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("new_ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("initiated_by", sa.Uuid(), nullable=True),
        sa.Column("initiated_by_role", sa.String(length=32), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("new_ends_at > new_starts_at", name="new_time_order_valid"),
        sa.CheckConstraint("old_ends_at > old_starts_at", name="old_time_order_valid"),
        sa.ForeignKeyConstraint(
            ["initiated_by"], ["users.id"], name=op.f("fk_lesson_reschedules_initiated_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id"], ["lessons.id"], name=op.f("fk_lesson_reschedules_lesson_id_lessons"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_lesson_reschedules")),
    )
    op.create_index(op.f("ix_lesson_reschedules_lesson_id"), "lesson_reschedules", ["lesson_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу lesson_reschedules.
    """
    op.drop_table("lesson_reschedules")
