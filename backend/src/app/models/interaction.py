"""
SqlAlchemy model for the score table.

A score exists when a student interacts with an offer.
"""

from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base
from datetime import datetime

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class StudentOfferInteraction(Base):
    __tablename__: str = "score"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student_profile.id", ondelete="CASCADE"))
    job_offer_id: Mapped[int] = mapped_column(ForeignKey("job_offer.id", ondelete="CASCADE"))

    student_profile = Mapped["StudentProfile"] = relationship(back_populates="StudentOfferInteraction")

    score: Mapped[float] = mapped_column(default=0, server_default=text("0"))

    # States
    masked_job: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )
    clicked_on_job: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )
    viewd_job_10_sec: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )
    saved_job: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )
    visited_job_site: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )
    applied_to_job: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=None,
        onupdate=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint("student_id", "job_offer_id", name="uq_s_student_offer"),
        CheckConstraint("value >= 0", name="ck_score_value")
    )
