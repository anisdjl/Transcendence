from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer


class Experience(Base):
    __tablename__ = "experience"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    min_years: Mapped[int | None] = mapped_column()
    max_years: Mapped[int | None] = mapped_column()

    job_offers: Mapped[list["JobOffer"]] = relationship(back_populates="experience")

    __table_args__ = (
        CheckConstraint("min_years >= 0", name="ck_experience_min_years"),
        CheckConstraint("max_years >= 0", name="ck_experience_max_years"),
        CheckConstraint("min_years <= max_years", name="ck_experience_range"),
    )
