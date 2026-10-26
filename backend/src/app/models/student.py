"""
SqlAlchemy model for the student profile table.
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger, Numeric, SmallInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.event import AppliedJob, SavedJob
    from app.models.skill import StudentSkill
    from app.models.student_contract_type import StudentContractType
    from app.models.student_education import Education
    from app.models.student_location import StudentLocationPreference
    from app.models.student_work_experience import WorkExperience
    from app.models.user import User
    from app.models.event import Event


class StudentProfile(Base):
    __tablename__: str = "student_profile"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("user.id", ondelete="CASCADE"))

    # Student Infos
    first_name: Mapped[str] = mapped_column()
    last_name: Mapped[str] = mapped_column()
    phone: Mapped[str | None] = mapped_column()
    bio: Mapped[str | None] = mapped_column()
    level: Mapped[Decimal] = mapped_column(Numeric(4, 2))
    cursus: Mapped[bool] = mapped_column()
    campus: Mapped[str] = mapped_column(index=True)
    cv_file: Mapped[str| None] = mapped_column()

    # Student Preferences
    desired_roles: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        default=list,
        server_default=text("'{}'")
    )
    min_salary: Mapped[int | None] = mapped_column()
    accepted_remote_levels: Mapped[list[int]] = mapped_column(
        ARRAY(SmallInteger),
        default=list,
        server_default=text("'{}'")
    )


    contract_types: Mapped[list["StudentContractType"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    location_preferences: Mapped[list["StudentLocationPreference"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Student Experiences and Education
    work_experiences: Mapped[list["WorkExperience"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    education: Mapped[list["Education"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )   

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    events: Mapped[list["Event"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Embeddings
    pref_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    inter_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    student_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)

    user: Mapped["User"] = relationship(back_populates="student_profile") # ?

    skills: Mapped[list["StudentSkill"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True
        )
    saved_jobs: Mapped[list["SavedJob"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True
        )
    applied_jobs: Mapped[list["AppliedJob"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True
        )
    nb_interactions: Mapped[int] = mapped_column(default=0)

    __table_args__=(
        UniqueConstraint("user_id", name="uq_student_profile_user_id"),
        CheckConstraint("min_salary >= 0",
        name="ck_student_min_salary"),
        CheckConstraint(
            "accepted_remote_levels <@ ARRAY[0, 1, 2, 3]::smallint[]",
            name="ck_student_accepted_remote_levels",
        ),
    )