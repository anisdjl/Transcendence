"""Merge friendship and user status revisions.

Revision ID: c0802b0f7a7b
Revises: 1f1477fc7617, 3586c37f9bec
"""

revision: str = "c0802b0f7a7b"
down_revision: tuple[str, ...] = ("1f1477fc7617", "3586c37f9bec")
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
