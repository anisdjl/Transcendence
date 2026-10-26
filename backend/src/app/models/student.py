import enum

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger, Numeric
from pgvector.sqlalchemy import Vector
from app.base import Base

if TYPE_CHECKING:
    from app.models.event import AppliedJob, SavedJob
    from app.models.skill import StudentSkill
    from app.models.user import User
    from app.models.student_work_experience import WorkExperience
    from app.models.student_education import Education



class RemoteLevelEnum(enum.Enum):
    no_filter = 0
    on_site = 2
    hybrid = 3
    full_remote = 4


class StudentProfile(Base):
    __tablename__: str = "student_profile"
    __table_args__ = (UniqueConstraint("user_id", name="uq_student_profile_user_id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("user.id"), ondelete="CASCADE")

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
    min_salary: Mapped[int | None] = mapped_column()
    remote_preferences: Mapped[int] = mapped_column(Enum(RemoteLevelEnum)) # Check if right ?
    # New tables
    work_experiences: Mapped[list["WorkExperience"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
    )
    education: Mapped[list["Education"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
    )    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Embeddings
    pref_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    inter_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    student_embeddings: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)

    user: Mapped["User"] = relationship(back_populates="student_profile")
    skills: Mapped[list["StudentSkill"]] = relationship(back_populates="student")
    saved_jobs: Mapped[list["SavedJob"]] = relationship(back_populates="student")
    applied_jobs: Mapped[list["AppliedJob"]] = relationship(back_populates="student")
    nb_interactions: Mapped[int] = mapped_column(default=0)
