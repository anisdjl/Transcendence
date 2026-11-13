"""merge heads

Revision ID: ffa18ecfcbc4
Revises: 3cb206bf2698, b4ea06d8c282
Create Date: 2026-11-11 10:44:13.151206

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "ffa18ecfcbc4"
down_revision: str | Sequence[str] | None = ("3cb206bf2698", "b4ea06d8c282")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
