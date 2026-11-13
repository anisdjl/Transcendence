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
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger, Numeric, SmallInteger

from app.base import Base
from app.models.enums import RemoteLevelEnum

if TYPE_CHECKING:
    from app.models.game import StudentGamification
    from app.models.interaction import StudentOfferInteraction
    from app.models.skill import StudentSkill
    from app.models.student_contract_type import StudentContractType
    from app.models.student_education import Education
    from app.models.student_friendship import Friendship
    from app.models.student_location import StudentLocationPreference
    from app.models.student_work_experience import WorkExperience
    from app.models.user import User


class StudentProfile(Base):
    __tablename__: str = "student_profile"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("user.id", ondelete="CASCADE")
    )

    friendships_as_a: Mapped[list["Friendship"]] = relationship(
        foreign_keys="Friendship.student_a_id",
        back_populates="student_a",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    friendships_as_b: Mapped[list["Friendship"]] = relationship(
        foreign_keys="Friendship.student_b_id",
        back_populates="student_b",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Student Infos
    first_name: Mapped[str] = mapped_column()
    last_name: Mapped[str] = mapped_column()
    phone: Mapped[str | None] = mapped_column()
    bio: Mapped[str | None] = mapped_column()
    level: Mapped[Decimal] = mapped_column(Numeric(4, 2))
    cursus: Mapped[bool] = mapped_column()
    campus: Mapped[str] = mapped_column(index=True)
    cv_file: Mapped[str | None] = mapped_column()

    # Student Preferences
    desired_roles: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, server_default=text("'{}'")
    )
    min_salary: Mapped[int | None] = mapped_column()
    # Values of RemoteLevelEnum. Empty means no constraint.
    accepted_remote_levels: Mapped[list[int]] = mapped_column(
        ARRAY(SmallInteger), default=list, server_default=text("'{}'")
    )

    contract_types: Mapped[list["StudentContractType"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    location_preferences: Mapped[list["StudentLocationPreference"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Student Experiences and Education
    work_experiences: Mapped[list["WorkExperience"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="(WorkExperience.end_date.desc().nulls_first(),WorkExperience.start_date.desc())",
    )
    education: Mapped[list["Education"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="(Education.end_date.desc().nulls_first(),Education.start_date.desc())",
    )
    skills: Mapped[list["StudentSkill"]] = relationship(
        back_populates="student_profile",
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
    interactions: Mapped[list["StudentOfferInteraction"]] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    nb_interactions: Mapped[int] = mapped_column(default=0, server_default=text("0"))

    # Embeddings: embedding = a * pref_embedding + (1 - a) * inter_embedding
    pref_embedding: Mapped[list[float] | None] = mapped_column(
        Vector(384), nullable=True
    )
    inter_embedding: Mapped[list[float] | None] = mapped_column(
        Vector(384), nullable=True
    )
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)

    user: Mapped["User"] = relationship(back_populates="student_profile")  # ?

    gamification: Mapped["StudentGamification | None"] = relationship(
        back_populates="student_profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
        lazy="joined",
    )

    __table_args__ = (
        UniqueConstraint("user_id", name="uq_student_profile_user_id"),
        CheckConstraint("min_salary >= 0", name="ck_student_min_salary"),
        CheckConstraint(
            "accepted_remote_levels <@ ARRAY["
            + ", ".join(str(level.value) for level in RemoteLevelEnum)
            + "]::smallint[]",
            name="ck_student_accepted_remote_levels",
        ),
    )
