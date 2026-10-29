"""merge heads

Revision ID: 8a96cbea759d
Revises: 1b1ef0b27117, 309867c90f81, decf2d3f4484
Create Date: 2026-10-28 10:47:12.599624

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = '8a96cbea759d'
down_revision: Union[str, Sequence[str], None] = ('1b1ef0b27117', '309867c90f81', 'decf2d3f4484')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
