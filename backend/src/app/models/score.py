"""
SqlAlchemy model for the score table.

A score exists when a student interacts with an offer.
"""


from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base


class Score(Base):
    __tablename__: str = "score"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student.id"))
    offer_id: Mapped[int] = mapped_column(ForeignKey("offer.id"))

    value: Mapped[float] = mapped_column()
    masked: Mapped[bool] = mapped_column(
        server_default=False
    )
    __table_args__ = (
        UniqueConstraint("student.id", "offer.id", name="uq_s_student_offer"),
        CheckConstraint("value >= 0", name="ck_score_value")
    )
