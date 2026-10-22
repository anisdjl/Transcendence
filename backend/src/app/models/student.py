from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger, Numeric

from app.base import Base

if TYPE_CHECKING:
    from app.models.event import AppliedJob, SavedJob
    from app.models.skill import StudentSkill
    from app.models.user import User


class StudentProfile(Base):
    __tablename__: str = "student_profile"
    __table_args__ = (UniqueConstraint("user_id", name="uq_student_profile_user_id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    first_name: Mapped[str] = mapped_column()
    last_name: Mapped[str] = mapped_column()
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("user.id"))

    cv_file: Mapped[str| None] = mapped_column()
    phone: Mapped[str | None] = mapped_column()
    bio: Mapped[str | None] = mapped_column()
    cursus: Mapped[bool] = mapped_column()
    level: Mapped[Decimal] = mapped_column(Numeric(4, 2))
    campus: Mapped[str] = mapped_column(index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="student_profile")
    skills: Mapped[list["StudentSkill"]] = relationship(back_populates="student")
    saved_jobs: Mapped[list["SavedJob"]] = relationship(back_populates="student")
    applied_jobs: Mapped[list["AppliedJob"]] = relationship(back_populates="student")
    nb_interactions: Mapped[int] = mapped_column(default=0)
