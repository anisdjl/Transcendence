"""
SQLAlchemy model for daily student visits.
"""

from datetime import date

from sqlalchemy import BigInteger, Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.base import Base


class StudentDaily(Base):
    __tablename__: str = "student_daily"

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        primary_key=True,
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    campus: Mapped[str] = mapped_column(String)
