"""
Friendhsip table that store the frienship relationships between pairs of students.

Resources:
- Many To Many: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html#relationships-many-to-many
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class Friendship(Base):
    __tablename__="friendship"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    student_a_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"))
    student_b_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"))

    student_a: Mapped["StudentProfile"] = relationship(foreign_keys=[student_a_id],back_populates="friendships_as_a")
    student_b: Mapped["StudentProfile"] = relationship(foreign_keys=[student_b_id],back_populates="friendships_as_b")

    __table_args__ = (
        UniqueConstraint("student_a_id", "student_b_id", name="uq_friendship_pair"),
        CheckConstraint("student_a_id < student_b_id", name="ck_friendship_order")
    )