"""
Создаёт таблицу lessons.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "489676d3a396"
down_revision: str | None = "2695b04d2112"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу lessons со всеми ограничениями и индексами.
    """
    op.create_table(
        "lessons",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("plan_item_id", sa.Uuid(), nullable=False),
        sa.Column("teacher_id", sa.Uuid(), nullable=True),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=24), server_default=sa.text("'planned'"), nullable=False),
        sa.Column("format", sa.String(length=16), server_default=sa.text("'offline'"), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("meeting_url", sa.String(length=2048), nullable=True),
        sa.Column("meeting_link_published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancellation_reason", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("format IN ('offline', 'online')", name="format_valid"),
        sa.CheckConstraint(
            "status IN ('planned', 'held', 'cancelled_by_school', 'cancelled_by_teacher')", name="status_valid"
        ),
        sa.CheckConstraint("ends_at > starts_at", name="time_order_valid"),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_lessons_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["plan_item_id"],
            ["course_plan_items.id"],
            name=op.f("fk_lessons_plan_item_id_course_plan_items"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["teacher_id"], ["users.id"], name=op.f("fk_lessons_teacher_id_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_lessons")),
    )
    op.create_index(op.f("ix_lessons_group_id"), "lessons", ["group_id"], unique=False)
    op.create_index(op.f("ix_lessons_plan_item_id"), "lessons", ["plan_item_id"], unique=False)
    op.create_index(op.f("ix_lessons_starts_at"), "lessons", ["starts_at"], unique=False)
    op.create_index(op.f("ix_lessons_teacher_id"), "lessons", ["teacher_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу lessons.
    """
    op.drop_table("lessons")
