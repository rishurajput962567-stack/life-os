"""Create the initial LIFE OS schema.

Revision ID: 0001_initial
Revises:
"""
from alembic import op

from main import Base

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # create_all is safe for the existing beta database: it creates only
    # missing tables. Existing tables and user data are left untouched.
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    # A destructive downgrade is intentionally avoided for user data.
    raise RuntimeError(
        "The initial LIFE OS schema cannot be downgraded automatically. "
        "Back up the database and plan a reviewed data migration instead."
    )
