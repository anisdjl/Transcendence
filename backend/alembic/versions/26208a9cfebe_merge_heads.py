"""merge heads

Revision ID: 26208a9cfebe
Revises: 3586c37f9bec, ffa18ecfcbc4
Create Date: 2026-11-11 13:35:39.313149

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = '26208a9cfebe'
down_revision: Union[str, Sequence[str], None] = ('3586c37f9bec', 'ffa18ecfcbc4')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
