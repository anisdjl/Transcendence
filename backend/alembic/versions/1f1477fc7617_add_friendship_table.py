"""add friendship table

Revision ID: 1f1477fc7617
Revises: 3e98f63ae89e
Create Date: 2026-11-10 15:17:39.399821

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1f1477fc7617"
down_revision: str | None = "3e98f63ae89e"
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Databases upgraded with the original 3586c37f9bec already have this table.
    op.create_table(
        "friendship",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("student_a_id", sa.BigInteger(), nullable=False),
        sa.Column("student_b_id", sa.BigInteger(), nullable=False),
        sa.CheckConstraint("student_a_id < student_b_id", name="ck_friendship_order"),
        sa.ForeignKeyConstraint(
            ["student_a_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["student_b_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("student_a_id", "student_b_id"),
        if_not_exists=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("friendship")
