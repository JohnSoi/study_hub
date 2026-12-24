"""
Создаёт таблицу group_students.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "16715c687d30"
down_revision: str | None = "ccd17630b9fe"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу group_students со всеми ограничениями и индексами.
    """
    op.create_table(
        "group_students",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'active'"), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("left_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("status IN ('active', 'transferred', 'completed', 'dropped')", name="status_valid"),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_group_students_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_group_students_student_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group_students")),
    )
    op.create_index(op.f("ix_group_students_group_id"), "group_students", ["group_id"], unique=False)
    op.create_index(op.f("ix_group_students_student_id"), "group_students", ["student_id"], unique=False)
    op.create_index(
        "uq_group_students_active_group_student",
        "group_students",
        ["group_id", "student_id"],
        unique=True,
        postgresql_where=sa.text("status = 'active'"),
    )


def downgrade() -> None:
    """
    Удаляет таблицу group_students.
    """
    op.drop_table("group_students")
