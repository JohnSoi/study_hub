"""
Создаёт таблицу teacher_profiles.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "54b920a65572"
down_revision: str | None = "7a38cb303650"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу teacher_profiles со всеми ограничениями и индексами.
    """
    op.create_table(
        "teacher_profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("photo_key", sa.String(length=255), nullable=True),
        sa.Column("is_public", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("published_by", sa.Uuid(), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["published_by"], ["users.id"], name=op.f("fk_teacher_profiles_published_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_teacher_profiles_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_teacher_profiles")),
        sa.UniqueConstraint("user_id", name="uq_teacher_profiles_user_id"),
    )
    op.create_index(op.f("ix_teacher_profiles_user_id"), "teacher_profiles", ["user_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу teacher_profiles.
    """
    op.drop_table("teacher_profiles")
