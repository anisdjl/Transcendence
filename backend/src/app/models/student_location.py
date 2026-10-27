"""
SqlAlchemy model for student location preferences.
"""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class StudentLocationPreference(Base):
    __tablename__ = "student_location_preference"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"), index=True
    )
    country_code: Mapped[str] = mapped_column(String(2), index=True)  # ISO, obligatoire
    region_code: Mapped[str | None] = mapped_column(ForeignKey("region.code"))
    department_code: Mapped[str | None] = mapped_column(ForeignKey("department.code"))
    location_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("location.id")
    )

    student_profile: Mapped["StudentProfile"] = relationship(
        back_populates="location_preferences"
    )
