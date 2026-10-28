"""
SqlAlchemy model for the student / offer interaction table.

One row per (student, offer) pair, created on the first event the student
sends about the offer. Each state column holds the date it was reached
(NULL = not reached), and score is recomputed from these states.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer
    from app.models.student import StudentProfile

class StudentOfferInteraction(Base):
    __tablename__: str = "student_offer_interaction"

    # id ?
    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        primary_key=True,
    )
    job_offer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("job_offer.id", ondelete="CASCADE"),
        primary_key=True,
        # The primary key only indexes lookups by student first.
        index=True,
    )

    score: Mapped[float] = mapped_column(default=0, server_default=text("0"))

    # States: written by the transitions only, never by onupdate
    clicked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    viewed_10s_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    saved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    site_visited_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    masked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    student_profile: Mapped["StudentProfile"] = relationship(
        back_populates="interactions"
    )
    
    job_offer: Mapped["JobOffer"] = relationship(
        back_populates="interactions"
    )

    job_offer: Mapped["JobOffer"] = relationship(
        back_populates="interactions"
    )

    __table_args__ = (
        CheckConstraint("score >= 0", name="ck_student_offer_interaction_score"),
    )
