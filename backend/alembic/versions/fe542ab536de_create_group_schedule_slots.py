"""
Создаёт таблицу group_schedule_slots.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "fe542ab536de"
down_revision: str | None = "c76b1b68c1f5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу group_schedule_slots со всеми ограничениями и индексами.
    """
    op.create_table(
        "group_schedule_slots",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("weekday", sa.SmallInteger(), nullable=False),
        sa.Column("starts_local_time", sa.Time(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("format", sa.String(length=16), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("meeting_url", sa.String(length=2048), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("format IN ('offline', 'online')", name="format_valid"),
        sa.CheckConstraint("duration_minutes > 0", name="duration_positive"),
        sa.CheckConstraint("weekday BETWEEN 1 AND 7", name="weekday_valid"),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_group_schedule_slots_group_id_groups"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group_schedule_slots")),
    )
    op.create_index(op.f("ix_group_schedule_slots_group_id"), "group_schedule_slots", ["group_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу group_schedule_slots.
    """
    op.drop_table("group_schedule_slots")
