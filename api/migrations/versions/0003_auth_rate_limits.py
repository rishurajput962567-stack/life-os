"""Add shared database-backed authentication rate-limit buckets.

Revision ID: 0003_auth_rate_limits
Revises: 0002_modules
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_auth_rate_limits"
down_revision = "0002_modules"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if not inspector.has_table("rate_limit_buckets"):
        op.create_table(
            "rate_limit_buckets",
            sa.Column("bucket_key", sa.String(64), primary_key=True),
            sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("request_count", sa.Integer(), nullable=False, server_default="0"),
        )


def downgrade() -> None:
    raise RuntimeError(
        "Automatic downgrade is disabled to protect LIFE OS operational data. "
        "Use a reviewed migration and backup plan."
    )
