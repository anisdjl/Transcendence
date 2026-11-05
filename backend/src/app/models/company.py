from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer


class Company(Base):
    __tablename__: str = "company"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(index=True)
    siren: Mapped[str | None] = mapped_column(String(9), unique=True)
    url_website: Mapped[str | None] = mapped_column()
    url_logo: Mapped[str | None] = mapped_column()

    job_offers: Mapped[list["JobOffer"]] = relationship(back_populates="company")

    __table_args__ = (
        CheckConstraint("siren ~ '^[0-9]{9}$'", name="ck_company_siren_format"),
    )


class JobRole(Base):
    __tablename__ = "job_role"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()

    job_offers: Mapped[list["JobOffer"]] = relationship(back_populates="job_role")
