"""
Создаёт таблицу makeup_bookings.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "137779806857"
down_revision: str | None = "e4a0aa5100f5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу makeup_bookings со всеми ограничениями и индексами.
    """
    op.create_table(
        "makeup_bookings",
        sa.Column("missed_attendance_id", sa.Uuid(), nullable=False),
        sa.Column("target_lesson_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'booked'"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.CheckConstraint("status IN ('booked', 'attended', 'missed', 'cancelled')", name="status_valid"),
        sa.ForeignKeyConstraint(
            ["missed_attendance_id"],
            ["attendance.id"],
            name=op.f("fk_makeup_bookings_missed_attendance_id_attendance"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_makeup_bookings_student_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["target_lesson_id"],
            ["lessons.id"],
            name=op.f("fk_makeup_bookings_target_lesson_id_lessons"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_makeup_bookings")),
        sa.UniqueConstraint("missed_attendance_id", name="uq_makeup_bookings_missed_attendance"),
    )
    op.create_index(
        op.f("ix_makeup_bookings_missed_attendance_id"), "makeup_bookings", ["missed_attendance_id"], unique=False
    )
    op.create_index(op.f("ix_makeup_bookings_student_id"), "makeup_bookings", ["student_id"], unique=False)
    op.create_index(op.f("ix_makeup_bookings_target_lesson_id"), "makeup_bookings", ["target_lesson_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу makeup_bookings.
    """
    op.drop_table("makeup_bookings")
