"""
Создаёт таблицу branches.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b8eef7c7f901"
down_revision: str | None = "a0805b9f6d6a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу branches со всеми ограничениями и индексами.
    """
    op.create_table(
        "branches",
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("address", sa.String(length=300), nullable=True),
        sa.Column("phone", sa.String(length=32), nullable=True),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("timezone", sa.String(length=64), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("is_online", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("is_public", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("closes_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("char_length(currency) = 3", name="currency_len_valid"),
        sa.CheckConstraint("is_online OR city IS NOT NULL", name="city_required_offline"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_branches")),
    )


def downgrade() -> None:
    """
    Удаляет таблицу branches.
    """
    op.drop_table("branches")
