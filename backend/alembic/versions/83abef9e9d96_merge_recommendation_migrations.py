"""merge recommendation migrations

Revision ID: 83abef9e9d96
Revises: decf2d3f4484, 1b1ef0b27117
Create Date: 2026-10-28 11:31:04.285932

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = '83abef9e9d96'
down_revision: Union[str, Sequence[str], None] = ('decf2d3f4484', '1b1ef0b27117')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
