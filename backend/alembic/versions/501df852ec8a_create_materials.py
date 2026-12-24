"""
Создаёт таблицу materials.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "501df852ec8a"
down_revision: str | None = "bdf779c7c82c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу materials со всеми ограничениями и индексами.
    """
    op.create_table(
        "materials",
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("module_id", sa.Uuid(), nullable=True),
        sa.Column("plan_item_id", sa.Uuid(), nullable=True),
        sa.Column("type", sa.String(length=16), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("file_key", sa.String(length=255), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=True),
        sa.Column("mime_type", sa.String(length=128), nullable=True),
        sa.Column("size_bytes", sa.BigInteger(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_via", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("created_via IN ('web', 'api', 'mcp', 'cli', 'system')", name="created_via_valid"),
        sa.CheckConstraint("type <> 'file' OR file_key IS NOT NULL", name="file_key_required"),
        sa.CheckConstraint("type = 'file' OR content IS NOT NULL", name="content_required"),
        sa.CheckConstraint("type IN ('text', 'link', 'file')", name="type_valid"),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users.id"], name=op.f("fk_materials_created_by_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_materials_group_id_groups"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["module_id"],
            ["course_modules.id"],
            name=op.f("fk_materials_module_id_course_modules"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["plan_item_id"],
            ["course_plan_items.id"],
            name=op.f("fk_materials_plan_item_id_course_plan_items"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_materials")),
    )
    op.create_index(op.f("ix_materials_group_id"), "materials", ["group_id"], unique=False)
    op.create_index(op.f("ix_materials_module_id"), "materials", ["module_id"], unique=False)
    op.create_index(op.f("ix_materials_plan_item_id"), "materials", ["plan_item_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу materials.
    """
    op.drop_table("materials")
