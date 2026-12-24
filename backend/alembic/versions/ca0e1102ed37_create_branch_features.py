"""
Создаёт таблицу branch_features.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "ca0e1102ed37"
down_revision: str | None = "b350cff8d23a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу branch_features со всеми ограничениями и индексами.
    """
    op.create_table(
        "branch_features",
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("feature_key", sa.String(length=64), nullable=False),
        sa.Column("enabled", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_branch_features_branch_id_branches"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_branch_features")),
        sa.UniqueConstraint("branch_id", "feature_key", name="uq_branch_features_branch_feature"),
    )
    op.create_index(op.f("ix_branch_features_branch_id"), "branch_features", ["branch_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу branch_features.
    """
    op.drop_table("branch_features")
