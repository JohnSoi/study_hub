"""
Создаёт таблицу teacher_rates.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "ebfda70ea2a9"
down_revision: str | None = "17f6c66f311c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу teacher_rates со всеми ограничениями и индексами.
    """
    op.create_table(
        "teacher_rates",
        sa.Column("teacher_id", sa.Uuid(), nullable=False),
        sa.Column("course_id", sa.Uuid(), nullable=True),
        sa.Column("amount_minor", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("amount_minor >= 0", name="amount_non_negative"),
        sa.CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        sa.CheckConstraint("valid_to IS NULL OR valid_to > valid_from", name="valid_window_valid"),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_teacher_rates_course_id_courses"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["teacher_id"], ["users.id"], name=op.f("fk_teacher_rates_teacher_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_teacher_rates")),
    )
    op.create_index(op.f("ix_teacher_rates_course_id"), "teacher_rates", ["course_id"], unique=False)
    op.create_index(op.f("ix_teacher_rates_teacher_id"), "teacher_rates", ["teacher_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу teacher_rates.
    """
    op.drop_table("teacher_rates")
