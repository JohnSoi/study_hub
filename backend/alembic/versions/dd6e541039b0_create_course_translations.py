"""
Создаёт таблицу course_translations.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "dd6e541039b0"
down_revision: str | None = "4f3dd602aa13"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу course_translations со всеми ограничениями и индексами.
    """
    op.create_table(
        "course_translations",
        sa.Column("course_id", sa.Uuid(), nullable=False),
        sa.Column("locale", sa.String(length=8), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_course_translations_course_id_courses"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_course_translations")),
        sa.UniqueConstraint("course_id", "locale", name="uq_course_translations_course_locale"),
    )
    op.create_index(op.f("ix_course_translations_course_id"), "course_translations", ["course_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу course_translations.
    """
    op.drop_table("course_translations")
