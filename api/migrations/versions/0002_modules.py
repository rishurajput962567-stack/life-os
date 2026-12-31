"""Add user-owned module records.
Revision ID: 0002_modules
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa
revision = "0002_modules"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("module_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("module_key", sa.String(40), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="active"),
        sa.Column("due_date", sa.String(10), nullable=True),
        sa.Column("details_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_module_records_user_id", "module_records", ["user_id"])
    op.create_index("ix_module_records_module_key", "module_records", ["module_key"])

def downgrade() -> None:
    op.drop_index("ix_module_records_module_key", table_name="module_records")
    op.drop_index("ix_module_records_user_id", table_name="module_records")
    op.drop_table("module_records")
