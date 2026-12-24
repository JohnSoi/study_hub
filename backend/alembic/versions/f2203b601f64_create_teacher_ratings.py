"""
Создаёт таблицу teacher_ratings.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "f2203b601f64"
down_revision: str | None = "71be02d9dd4e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу teacher_ratings со всеми ограничениями и индексами.
    """
    op.create_table(
        "teacher_ratings",
        sa.Column("teacher_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("rating", sa.SmallInteger(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("comment_status", sa.String(length=16), nullable=True),
        sa.Column("comment_is_public", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("moderated_by", sa.Uuid(), nullable=True),
        sa.Column("moderated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("moderation_reason", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "NOT comment_is_public OR comment_status = 'approved'", name="comment_public_requires_approval"
        ),
        sa.CheckConstraint(
            "comment_status IS NULL OR comment_status IN ('pending', 'approved', 'rejected')",
            name="comment_status_valid",
        ),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name="rating_valid"),
        sa.CheckConstraint("teacher_id <> student_id", name="distinct_users_valid"),
        sa.ForeignKeyConstraint(
            ["moderated_by"], ["users.id"], name=op.f("fk_teacher_ratings_moderated_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_teacher_ratings_student_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["teacher_id"], ["users.id"], name=op.f("fk_teacher_ratings_teacher_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_teacher_ratings")),
        sa.UniqueConstraint("teacher_id", "student_id", name="uq_teacher_ratings_teacher_student"),
    )
    op.create_index(op.f("ix_teacher_ratings_student_id"), "teacher_ratings", ["student_id"], unique=False)
    op.create_index(op.f("ix_teacher_ratings_teacher_id"), "teacher_ratings", ["teacher_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу teacher_ratings.
    """
    op.drop_table("teacher_ratings")
