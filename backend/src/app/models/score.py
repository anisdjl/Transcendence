"""
SqlAlchemy model for the score table.

A score exists when a student interacts with an offer.
"""


from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base


class Score(Base):
    __tablename__: str = "score"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student_profile.id", ondelete="CASCADE"))
    offer_id: Mapped[int] = mapped_column(ForeignKey("job_offer.id", ondelete="CASCADE"))

    value: Mapped[float] = mapped_column()
    masked: Mapped[bool] = mapped_column(
        server_default=text("false")
    )
    __table_args__ = (
        UniqueConstraint("student_profile", "job_offer", name="uq_s_student_offer"),
        CheckConstraint("value >= 0", name="ck_score_value")
    )
