"""change constraint

Revision ID: 8e19b2cf4c31
Revises: 734fca438506
Create Date: 2026-10-22 14:25:34.498078

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8e19b2cf4c31"
down_revision: str | Sequence[str] | None = "734fca438506"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("ck_a2f", "user", type_="check")
    op.create_check_constraint(
        "ck_a2f",
        "user",
        "(is_a2f_enabled = FALSE) OR (a2f IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint("ck_a2f", "user", type_="check")
    op.create_check_constraint(
        "ck_a2f",
        "user",
        "(a2f IS NOT NULL) = is_a2f_enabled",
    )
