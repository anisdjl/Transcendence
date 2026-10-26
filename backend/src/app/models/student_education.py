"""
SqlAlchemy model for student education experiences.
"""
from datetime import datetime, date
from app.models.student import StudentProfile
from app.base import Base
from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func, Enum, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger, Numeric


class Education(Base):
    __tablename__ = "education"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        index=True,
    )
    title: Mapped[str] = mapped_column()
    school: Mapped[str | None] = mapped_column()
    degree: Mapped[str | None] = mapped_column()
    field_of_study: Mapped[str | None] = mapped_column()
    description: Mapped[str | None] = mapped_column()
    start_date: Mapped[date | None] = mapped_column()
    end_date: Mapped[date | None] = mapped_column()  # NULL = en cours

    student_profile: Mapped["StudentProfile"] = relationship(back_populates="education")

    __table_args__ = (
        CheckConstraint("start_date <= end_date", name="ck_education_dates"),
    )
