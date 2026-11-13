"""Add user status.

Revision ID: 3586c37f9bec
Revises: 92286208155d
Create Date: 2026-11-06 13:18:36.166645

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3586c37f9bec"
down_revision: str | None = "92286208155d"
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "user",
        sa.Column("status", sa.String(), nullable=False, server_default="offline"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("user", "status")
