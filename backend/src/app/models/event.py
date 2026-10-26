from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class Event(Base):
    __tablename__: str = "event"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"), index=True)
    job_offer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("job_offer.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    event_type: Mapped[str] = mapped_column()
    dwell_time_seconds: Mapped[int | None] = mapped_column()

    student: Mapped["StudentProfile"] = relationship(back_populates="events")

    __table_args__ = (
        CheckConstraint(
            "event_type IN ('click_job', 'view_job', 'save_job', 'unsave_job',  'click_apply', 'mask_job')",
            name="ck_event_type",
        ),
        CheckConstraint("dwell_time_seconds >= 0", name="ck_event_dwell_time"),
        CheckConstraint(
            "(event_type = 'view_job' AND dwell_time_seconds IS NOT NULL) OR "
            "(event_type <> 'view_job' AND dwell_time_seconds IS NULL)",
            name="ck_event_view_dwell_time",
        ),
    )


class SavedJob(Base):
    __tablename__: str = "saved_job"

    job_offer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("job_offer.id", ondelete="CASCADE"), primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"), primaryKey=True
    )
    saved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    student: Mapped["StudentProfile"] = relationship(back_populates="saved_jobs")


class AppliedJob(Base):
    __tablename__: str = "applied_job"

    job_offer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("job_offer.id", ondelete="CASCADE"), primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"), primaryKey=True
    )
    applied_at: Mapped[datetime] = mapped_column(server_default=func.now())

    student: Mapped["StudentProfile"] = relationship(back_populates="applied_jobs")
