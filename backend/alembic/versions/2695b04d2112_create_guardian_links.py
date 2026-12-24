"""
Создаёт таблицу guardian_links.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "2695b04d2112"
down_revision: str | None = "16715c687d30"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу guardian_links со всеми ограничениями и индексами.
    """
    op.create_table(
        "guardian_links",
        sa.Column("guardian_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("relation", sa.String(length=32), server_default=sa.text("'parent'"), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'pending'"), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'active', 'revoked')", name="status_valid"),
        sa.CheckConstraint("guardian_id <> student_id", name="distinct_users_valid"),
        sa.ForeignKeyConstraint(
            ["guardian_id"], ["users.id"], name=op.f("fk_guardian_links_guardian_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_guardian_links_student_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_guardian_links")),
    )
    op.create_index(op.f("ix_guardian_links_guardian_id"), "guardian_links", ["guardian_id"], unique=False)
    op.create_index(op.f("ix_guardian_links_student_id"), "guardian_links", ["student_id"], unique=False)
    op.create_index(
        "uq_guardian_links_active_pair",
        "guardian_links",
        ["guardian_id", "student_id"],
        unique=True,
        postgresql_where=sa.text("status IN ('pending', 'active')"),
    )


def downgrade() -> None:
    """
    Удаляет таблицу guardian_links.
    """
    op.drop_table("guardian_links")
