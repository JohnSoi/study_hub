"""
Создаёт таблицу courses.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "4f3dd602aa13"
down_revision: str | None = "ca0e1102ed37"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу courses со всеми ограничениями и индексами.
    """
    op.create_table(
        "courses",
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("owner_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False),
        sa.Column("is_public", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("delivery", sa.String(length=16), server_default=sa.text("'offline'"), nullable=False),
        sa.Column("lesson_duration_minutes", sa.Integer(), server_default=sa.text("60"), nullable=False),
        sa.Column(
            "allowed_start_times",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("meeting_link_lead_minutes", sa.Integer(), server_default=sa.text("30"), nullable=False),
        sa.Column("created_via", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("created_via IN ('web', 'api', 'mcp', 'cli', 'system')", name="created_via_valid"),
        sa.CheckConstraint("delivery IN ('offline', 'online')", name="delivery_valid"),
        sa.CheckConstraint("status IN ('draft', 'published', 'archived')", name="status_valid"),
        sa.CheckConstraint("lesson_duration_minutes > 0", name="lesson_duration_positive"),
        sa.CheckConstraint("meeting_link_lead_minutes >= 0", name="meeting_link_lead_non_negative"),
        sa.ForeignKeyConstraint(
            ["owner_id"], ["users.id"], name=op.f("fk_courses_owner_id_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_courses")),
    )
    op.create_index(op.f("ix_courses_owner_id"), "courses", ["owner_id"], unique=False)
    op.create_index("uq_courses_slug_lower", "courses", [sa.literal_column("lower(slug)")], unique=True)


def downgrade() -> None:
    """
    Удаляет таблицу courses.
    """
    op.drop_table("courses")
