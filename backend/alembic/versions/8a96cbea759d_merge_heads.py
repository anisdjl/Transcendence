"""merge heads

Revision ID: 8a96cbea759d
Revises: 1b1ef0b27117, 309867c90f81
Create Date: 2026-10-28 10:47:12.599624

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "8a96cbea759d"
down_revision: str | Sequence[str] | None = ("1b1ef0b27117", "309867c90f81")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
