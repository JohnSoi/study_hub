"""
Создаёт таблицу subscriptions.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0e3b21a54e67"
down_revision: str | None = "d4a6fa056121"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу subscriptions со всеми ограничениями и индексами.
    """
    op.create_table(
        "subscriptions",
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("lessons_total", sa.Integer(), nullable=False),
        sa.Column("lessons_used", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'active'"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("status IN ('active', 'exhausted', 'expired', 'cancelled')", name="status_valid"),
        sa.CheckConstraint("lessons_total > 0", name="lessons_total_positive"),
        sa.CheckConstraint("lessons_used <= lessons_total", name="lessons_used_within_total"),
        sa.CheckConstraint("lessons_used >= 0", name="lessons_used_non_negative"),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_subscriptions_course_id_courses"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_subscriptions_student_id_users"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_subscriptions")),
    )
    op.create_index(op.f("ix_subscriptions_course_id"), "subscriptions", ["course_id"], unique=False)
    op.create_index(op.f("ix_subscriptions_student_id"), "subscriptions", ["student_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу subscriptions.
    """
    op.drop_table("subscriptions")
