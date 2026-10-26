"""
SqlAlchemy model for student contract type preferences.
"""
import enum
from datetime import date

from sqlalchemy import CheckConstraint, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base
from app.models.job import ContractType
from app.models.location import Location
from app.models.student import StudentProfile


class RemoteLevelEnum(enum.Enum):
    no_filter = 0
    on_site = 2
    hybrid = 3
    full_remote = 4


class StudentContractType(Base):
    __tablename__ = "student_contract_type"

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id", ondelete="CASCADE"),
        primary_key=True,
    )
    contract_type_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("contract_type.id"), primary_key=True
    )

    contract_type: Mapped["ContractType"] = relationship()
    student_profile: Mapped["StudentProfile"] = relationship(back_populates="contract_types")