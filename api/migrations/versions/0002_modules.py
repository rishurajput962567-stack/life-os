"""Add user-owned module records.

Revision ID: 0002_modules
Revises: 0001_initial

The initial beta migration uses Base.metadata.create_all(), which may already
create this table (and its indexes) when the model is present. Keep this
revision safe for both fresh databases and databases initialized by that
metadata-based migration.
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_modules"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("module_records"):
        op.create_table(
            "module_records",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("module_key", sa.String(40), nullable=False),
            sa.Column("title", sa.String(200), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column(
                "status", sa.String(30), nullable=False, server_default="active"
            ),
            sa.Column("due_date", sa.String(10), nullable=True),
            sa.Column(
                "details_json", sa.Text(), nullable=False, server_default="{}"
            ),
            sa.Column(
                "created_at", sa.DateTime(timezone=True), nullable=False
            ),
        )

    # create_all() in 0001 may have created the indexes as well.
    inspector = sa.inspect(bind)
    existing_indexes = {item["name"] for item in inspector.get_indexes("module_records")}
    if "ix_module_records_user_id" not in existing_indexes:
        op.create_index(
            "ix_module_records_user_id", "module_records", ["user_id"]
        )
    if "ix_module_records_module_key" not in existing_indexes:
        op.create_index(
            "ix_module_records_module_key", "module_records", ["module_key"]
        )


def downgrade() -> None:
    # This revision is safe to reverse only when its objects were created
    # here. Avoid dropping data that may have been created by 0001 create_all.
    raise RuntimeError(
        "Automatic downgrade is disabled to protect LIFE OS user data. "
        "Use a reviewed backup and migration plan."
    )
