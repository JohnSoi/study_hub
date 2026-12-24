"""
Создаёт таблицу leads.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "6b3099c1c72d"
down_revision: str | None = "bb79f907c70e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Создаёт таблицу leads со всеми ограничениями и индексами.
    """
    op.create_table(
        "leads",
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("phone", sa.Text(), nullable=True),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("source", sa.String(length=16), server_default=sa.text("'site'"), nullable=False),
        sa.Column("course_id", sa.Uuid(), nullable=True),
        sa.Column("branch_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=16), server_default=sa.text("'new'"), nullable=False),
        sa.Column("assigned_manager_id", sa.Uuid(), nullable=True),
        sa.Column("student_id", sa.Uuid(), nullable=True),
        sa.Column("group_id", sa.Uuid(), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_via", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column("anonymized_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("created_via IN ('web', 'api', 'mcp', 'cli', 'system')", name="created_via_valid"),
        sa.CheckConstraint("source IN ('site', 'manager', 'referral', 'other')", name="source_valid"),
        sa.CheckConstraint(
            "status IN ('new', 'contacted', 'trial', 'accepted', 'rejected', 'lost')", name="status_valid"
        ),
        sa.ForeignKeyConstraint(
            ["assigned_manager_id"], ["users.id"], name=op.f("fk_leads_assigned_manager_id_users"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["branch_id"], ["branches.id"], name=op.f("fk_leads_branch_id_branches"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["course_id"], ["courses.id"], name=op.f("fk_leads_course_id_courses"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["group_id"], ["groups.id"], name=op.f("fk_leads_group_id_groups"), ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], name=op.f("fk_leads_student_id_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_leads")),
    )
    op.create_index(op.f("ix_leads_assigned_manager_id"), "leads", ["assigned_manager_id"], unique=False)
    op.create_index(op.f("ix_leads_branch_id"), "leads", ["branch_id"], unique=False)
    op.create_index("ix_leads_branch_status", "leads", ["branch_id", "status"], unique=False)
    op.create_index(op.f("ix_leads_course_id"), "leads", ["course_id"], unique=False)
    op.create_index(op.f("ix_leads_group_id"), "leads", ["group_id"], unique=False)
    op.create_index(op.f("ix_leads_student_id"), "leads", ["student_id"], unique=False)


def downgrade() -> None:
    """
    Удаляет таблицу leads.
    """
    op.drop_table("leads")
