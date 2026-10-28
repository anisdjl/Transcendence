"""add applied_job table

Revision ID: b3f1c2d4e5a6
Revises: e8361b22add9
Create Date: 2026-10-21 18:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b3f1c2d4e5a6"
down_revision: str | Sequence[str] | None = "e8361b22add9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "applied_job",
        sa.Column("job_offer_id", sa.BigInteger(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "applied_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["job_offer_id"],
            ["job_offer.id"],
        ),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["student_profile.id"],
        ),
        sa.PrimaryKeyConstraint("job_offer_id", "student_id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("applied_job")
