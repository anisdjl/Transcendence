"""reco: student preferences and student/offer interactions

Replaces event, saved_job and applied_job by student_offer_interaction,
moves the embeddings from user to student_profile, adds the student
preferences tables and the delete cascades.

Revision ID: decf2d3f4484
Revises: b3f1c2d4e5a6
Create Date: 2026-10-26 12:00:00.000000

"""

from collections.abc import Sequence

import pgvector.sqlalchemy
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "decf2d3f4484"
down_revision: str | Sequence[str] | None = "b3f1c2d4e5a6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Old interaction storage
    op.drop_table("event")
    op.drop_table("saved_job")
    op.drop_table("applied_job")

    # Embeddings now live on student_profile
    op.drop_column("user", "embedding")

    # student_profile
    op.drop_constraint(
        "student_profile_user_id_fkey", "student_profile", type_="foreignkey"
    )
    op.create_foreign_key(
        "student_profile_user_id_fkey",
        "student_profile",
        "user",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "desired_roles",
            postgresql.ARRAY(sa.String()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.add_column(
        "student_profile", sa.Column("min_salary", sa.Integer(), nullable=True)
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "accepted_remote_levels",
            postgresql.ARRAY(sa.SmallInteger()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "nb_interactions",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "pref_embedding",
            pgvector.sqlalchemy.vector.VECTOR(dim=384),
            nullable=True,
        ),
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "inter_embedding",
            pgvector.sqlalchemy.vector.VECTOR(dim=384),
            nullable=True,
        ),
    )
    op.add_column(
        "student_profile",
        sa.Column(
            "embedding",
            pgvector.sqlalchemy.vector.VECTOR(dim=384),
            nullable=True,
        ),
    )
    op.create_check_constraint(
        "ck_student_min_salary", "student_profile", "min_salary >= 0"
    )
    op.create_check_constraint(
        "ck_student_accepted_remote_levels",
        "student_profile",
        "accepted_remote_levels <@ ARRAY[0, 1, 2]::smallint[]",
    )

    # job_offer
    op.drop_constraint(
        "job_offer_submitted_by_user_id_fkey", "job_offer", type_="foreignkey"
    )
    op.create_foreign_key(
        "job_offer_submitted_by_user_id_fkey",
        "job_offer",
        "user",
        ["submitted_by_user_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_check_constraint(
        "ck_job_offer_remote_level", "job_offer", "remote_level IN (0, 1, 2)"
    )
    op.create_index(
        "hnsw_cosine_idx",
        "job_offer",
        ["embedding"],
        unique=False,
        postgresql_using="hnsw",
        postgresql_with={"m": 32, "ef_construction": 200},
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )

    # Cascades on the existing association tables
    op.drop_constraint("job_skill_job_offer_id_fkey", "job_skill", type_="foreignkey")
    op.create_foreign_key(
        "job_skill_job_offer_id_fkey",
        "job_skill",
        "job_offer",
        ["job_offer_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_constraint(
        "student_skill_student_id_fkey", "student_skill", type_="foreignkey"
    )
    op.create_foreign_key(
        "student_skill_student_id_fkey",
        "student_skill",
        "student_profile",
        ["student_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # Student preferences
    op.create_table(
        "student_contract_type",
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("contract_type_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["contract_type_id"],
            ["contract_type.id"],
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("student_id", "contract_type_id"),
    )
    op.create_table(
        "student_location_preference",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("region_code", sa.String(), nullable=True),
        sa.Column("department_code", sa.String(), nullable=True),
        sa.Column("location_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["department_code"],
            ["department.code"],
        ),
        sa.ForeignKeyConstraint(
            ["location_id"],
            ["location.id"],
        ),
        sa.ForeignKeyConstraint(
            ["region_code"],
            ["region.code"],
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_student_location_preference_country_code"),
        "student_location_preference",
        ["country_code"],
        unique=False,
    )
    op.create_index(
        op.f("ix_student_location_preference_student_id"),
        "student_location_preference",
        ["student_id"],
        unique=False,
    )

    # Student background
    op.create_table(
        "education",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("school", sa.String(), nullable=True),
        sa.Column("degree", sa.String(), nullable=True),
        sa.Column("field_of_study", sa.String(), nullable=True),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.CheckConstraint("start_date <= end_date", name="ck_education_dates"),
        sa.ForeignKeyConstraint(
            ["student_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_education_student_id"), "education", ["student_id"], unique=False
    )
    op.create_table(
        "work_experience",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("organization", sa.String(), nullable=True),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.CheckConstraint("start_date <= end_date", name="ck_work_experience_dates"),
        sa.ForeignKeyConstraint(
            ["student_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_work_experience_student_id"),
        "work_experience",
        ["student_id"],
        unique=False,
    )

    # Student / offer interactions
    op.create_table(
        "student_offer_interaction",
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("job_offer_id", sa.BigInteger(), nullable=False),
        sa.Column("score", sa.Float(), server_default=sa.text("0"), nullable=False),
        sa.Column("clicked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("viewed_10s_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("saved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("site_visited_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("applied_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("masked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("score >= 0", name="ck_student_offer_interaction_score"),
        sa.ForeignKeyConstraint(["job_offer_id"], ["job_offer.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["student_id"], ["student_profile.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("student_id", "job_offer_id"),
    )
    op.create_index(
        op.f("ix_student_offer_interaction_job_offer_id"),
        "student_offer_interaction",
        ["job_offer_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_student_offer_interaction_job_offer_id"),
        table_name="student_offer_interaction",
    )
    op.drop_table("student_offer_interaction")
    op.drop_index(op.f("ix_work_experience_student_id"), table_name="work_experience")
    op.drop_table("work_experience")
    op.drop_index(op.f("ix_education_student_id"), table_name="education")
    op.drop_table("education")
    op.drop_index(
        op.f("ix_student_location_preference_student_id"),
        table_name="student_location_preference",
    )
    op.drop_index(
        op.f("ix_student_location_preference_country_code"),
        table_name="student_location_preference",
    )
    op.drop_table("student_location_preference")
    op.drop_table("student_contract_type")

    op.drop_constraint(
        "student_skill_student_id_fkey", "student_skill", type_="foreignkey"
    )
    op.create_foreign_key(
        "student_skill_student_id_fkey",
        "student_skill",
        "student_profile",
        ["student_id"],
        ["id"],
    )
    op.drop_constraint("job_skill_job_offer_id_fkey", "job_skill", type_="foreignkey")
    op.create_foreign_key(
        "job_skill_job_offer_id_fkey",
        "job_skill",
        "job_offer",
        ["job_offer_id"],
        ["id"],
    )

    op.drop_index("hnsw_cosine_idx", table_name="job_offer")
    op.drop_constraint("ck_job_offer_remote_level", "job_offer", type_="check")
    op.drop_constraint(
        "job_offer_submitted_by_user_id_fkey", "job_offer", type_="foreignkey"
    )
    op.create_foreign_key(
        "job_offer_submitted_by_user_id_fkey",
        "job_offer",
        "user",
        ["submitted_by_user_id"],
        ["id"],
    )

    op.drop_constraint(
        "ck_student_accepted_remote_levels", "student_profile", type_="check"
    )
    op.drop_constraint("ck_student_min_salary", "student_profile", type_="check")
    op.drop_column("student_profile", "embedding")
    op.drop_column("student_profile", "inter_embedding")
    op.drop_column("student_profile", "pref_embedding")
    op.drop_column("student_profile", "nb_interactions")
    op.drop_column("student_profile", "accepted_remote_levels")
    op.drop_column("student_profile", "min_salary")
    op.drop_column("student_profile", "desired_roles")
    op.drop_constraint(
        "student_profile_user_id_fkey", "student_profile", type_="foreignkey"
    )
    op.create_foreign_key(
        "student_profile_user_id_fkey",
        "student_profile",
        "user",
        ["user_id"],
        ["id"],
    )

    op.add_column(
        "user",
        sa.Column(
            "embedding",
            pgvector.sqlalchemy.vector.VECTOR(dim=384),
            nullable=True,
        ),
    )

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
    op.create_table(
        "saved_job",
        sa.Column("job_offer_id", sa.BigInteger(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "saved_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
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
    op.create_table(
        "event",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("job_offer_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("dwell_time_seconds", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(event_type = 'view_job' AND dwell_time_seconds IS NOT NULL) OR (event_type <> 'view_job' AND dwell_time_seconds IS NULL)",
            name="ck_event_view_dwell_time",
        ),
        sa.CheckConstraint(
            "event_type IN ('click_job', 'view_job', 'save_job', 'unsave_job',  'click_apply', 'mask_job')",
            name="ck_event_type",
        ),
        sa.CheckConstraint("dwell_time_seconds >= 0", name="ck_event_dwell_time"),
        sa.ForeignKeyConstraint(
            ["job_offer_id"],
            ["job_offer.id"],
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["user.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_event_job_offer_id"), "event", ["job_offer_id"], unique=False
    )
    op.create_index(op.f("ix_event_user_id"), "event", ["user_id"], unique=False)
