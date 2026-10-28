"""
SqlAlchemy model for student contract type preferences.
"""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import ContractType
    from app.models.student import StudentProfile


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
    student_profile: Mapped["StudentProfile"] = relationship(
        back_populates="contract_types"
    )
