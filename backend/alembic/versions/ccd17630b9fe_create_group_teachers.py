"""
Создаёт таблицу group_teachers.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "ccd17630b9fe"
down_revision: str | None = "fe542ab536de"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу group_teachers со всеми ограничениями и индексами.
    """
    op.create_table(
        "group_teachers",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("teacher_id", sa.Uuid(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("assigned_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("unassigned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_group_teachers_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["teacher_id"], ["users.id"], name=op.f("fk_group_teachers_teacher_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group_teachers")),
    )
    op.create_index(op.f("ix_group_teachers_group_id"), "group_teachers", ["group_id"], unique=False)
    op.create_index(op.f("ix_group_teachers_teacher_id"), "group_teachers", ["teacher_id"], unique=False)
    op.create_index(
        "uq_group_teachers_active",
        "group_teachers",
        ["group_id", "teacher_id"],
        unique=True,
        postgresql_where=sa.text("unassigned_at IS NULL"),
    )
    op.create_index(
        "uq_group_teachers_primary_active",
        "group_teachers",
        ["group_id"],
        unique=True,
        postgresql_where=sa.text("is_primary AND unassigned_at IS NULL"),
    )


def downgrade() -> None:
    """
    Удаляет таблицу group_teachers.
    """
    op.drop_table("group_teachers")
