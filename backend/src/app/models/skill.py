from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer
    from app.models.student import StudentProfile


class Skill(Base):
    __tablename__: str = "skill"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column()
    slug: Mapped[str] = mapped_column(index=True, unique=True)


class StudentSkill(Base):
    __tablename__: str = "student_skill"

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        primary_key=True,
    )
    skill_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("skill.id"), primary_key=True
    )
    skill: Mapped["Skill"] = relationship()

    student_profile: Mapped["StudentProfile"] = relationship(back_populates="skills")


class JobSkill(Base):
    __tablename__: str = "job_skill"

    job_offer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("job_offer.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("skill.id"), primary_key=True
    )
    skill: Mapped["Skill"] = relationship()
    is_necessary: Mapped[bool] = mapped_column(default=False)

    job_offer: Mapped["JobOffer"] = relationship(back_populates="skills")
