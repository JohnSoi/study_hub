"""
Создаёт таблицу lesson_change_requests.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "d618e117908c"
down_revision: str | None = "6e74dac7bf61"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу lesson_change_requests со всеми ограничениями и индексами.
    """
    op.create_table(
        "lesson_change_requests",
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("requested_starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'pending'"), nullable=False),
        sa.Column("decided_by", sa.Uuid(), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("decision_comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'approved', 'rejected', 'cancelled')", name="status_valid"),
        sa.ForeignKeyConstraint(
            ["decided_by"], ["users.id"], name=op.f("fk_lesson_change_requests_decided_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id"], ["lessons.id"], name=op.f("fk_lesson_change_requests_lesson_id_lessons"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_lesson_change_requests_student_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_lesson_change_requests")),
    )
    op.create_index(op.f("ix_lesson_change_requests_lesson_id"), "lesson_change_requests", ["lesson_id"], unique=False)
    op.create_index(
        op.f("ix_lesson_change_requests_student_id"), "lesson_change_requests", ["student_id"], unique=False
    )


def downgrade() -> None:
    """
    Удаляет таблицу lesson_change_requests.
    """
    op.drop_table("lesson_change_requests")
