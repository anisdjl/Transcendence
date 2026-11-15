from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from .student import StudentProfile


class StudentGamification(Base):
    __tablename__ = "student_gamification"

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        primary_key=True,
    )

    xp: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", nullable=False
    )
    level: Mapped[int] = mapped_column(
        Integer, default=1, server_default="1", nullable=False
    )

    current_streak: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", nullable=False
    )
    longest_streak: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", nullable=False
    )
    last_activity: Mapped[date | None] = mapped_column(Date, nullable=True)

    # relations
    student_profile: Mapped["StudentProfile"] = relationship(
        back_populates="gamification"
    )
    badges: Mapped[list["StudentBadge"]] = relationship(
        back_populates="gamification",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class StudentBadge(Base):
    __tablename__ = "student_badge"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_gamification.student_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    badge_code: Mapped[str] = mapped_column(String(50), nullable=False)
    earned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    gamification: Mapped["StudentGamification"] = relationship(back_populates="badges")

    __table_args__ = (
        UniqueConstraint("student_id", "badge_code", name="uq_student_badge"),
    )
