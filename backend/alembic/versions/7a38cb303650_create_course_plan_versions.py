"""
Создаёт таблицу course_plan_versions.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "7a38cb303650"
down_revision: str | None = "e055b6d28b47"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу course_plan_versions со всеми ограничениями и индексами.
    """
    op.create_table(
        "course_plan_versions",
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column(
            "snapshot", postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("published_by", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("version >= 1", name="version_positive"),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_course_plan_versions_course_id_courses"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["published_by"], ["users.id"], name=op.f("fk_course_plan_versions_published_by_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_course_plan_versions")),
        sa.UniqueConstraint("course_id", "version", name="uq_course_plan_versions_course_version"),
    )
    op.create_index(op.f("ix_course_plan_versions_course_id"), "course_plan_versions", ["course_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу course_plan_versions.
    """
    op.drop_table("course_plan_versions")
