"""
Friendhsip table that store the frienship relationships between pairs of students.

Resources:
- Many To Many: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html#relationships-many-to-many
"""

from datetime import datetime
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger
from app.base import Base
from app.models.student import StudentProfile


class Friendship(Base):
    __tablename__="friendship"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    created_at: Mapped[datetime] = mapped_column()
    updated_at: Mapped[datetime] = mapped_column()

    student_a_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("student_profile.id", ondelete="CASCADE"), nullable=False)
    student_b_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("student_profile.id", on_delete="CASCADE"), nullable=False)

    student_a: Mapped[StudentProfile] = relationship(back_populates="friendship")
    student_b: Mapped[StudentProfile] = relationship(back_populates="friendship")

