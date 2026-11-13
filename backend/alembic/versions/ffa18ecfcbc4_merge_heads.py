"""merge heads

Revision ID: ffa18ecfcbc4
Revises: 3cb206bf2698, b4ea06d8c282
Create Date: 2026-11-11 10:44:13.151206

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = 'ffa18ecfcbc4'
down_revision: Union[str, Sequence[str], None] = ('3cb206bf2698', 'b4ea06d8c282')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
