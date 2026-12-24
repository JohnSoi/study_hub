"""
Создаёт таблицу calendar_feed_tokens.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a0805b9f6d6a"
down_revision: str | None = "50920faa7dbf"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу calendar_feed_tokens со всеми ограничениями и индексами.
    """
    op.create_table(
        "calendar_feed_tokens",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_calendar_feed_tokens_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_calendar_feed_tokens")),
        sa.UniqueConstraint("token_hash", name="uq_calendar_feed_tokens_token_hash"),
    )
    op.create_index(op.f("ix_calendar_feed_tokens_user_id"), "calendar_feed_tokens", ["user_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу calendar_feed_tokens.
    """
    op.drop_table("calendar_feed_tokens")
