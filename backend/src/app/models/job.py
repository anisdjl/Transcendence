from datetime import date, datetime
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.skill import JobSkill
    from app.models.student import StudentProfile


class JobOffer(Base):
    __tablename__: str = "job_offer"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True)
    company_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("company.id"),
        index=True)
    submitted_by_user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("user.id"),
        index=True)
    source_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("source.id"),
        index=True)
    external_id: Mapped[str | None] = mapped_column()

    title: Mapped[str] = mapped_column()
    description: Mapped[str | None] = mapped_column()
    job_role_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("job_role.id"),
        index=True)
    sector_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("sector.id"),
        index=True)
    contract_type_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("contract_type.id"),
        index=True)
    remote_level: Mapped[int | None] = mapped_column()
    application_url: Mapped[str | None] = mapped_column()
    start_date: Mapped[date | None] = mapped_column()
    salary_min: Mapped[int | None] = mapped_column()
    salary_max: Mapped[int | None] = mapped_column()
    status: Mapped[str] = mapped_column(default="draft")

    published_at: Mapped[datetime | None] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(),
                                                 onupdate=func.now())

    company: Mapped["Company"] = relationship("Company",
                                              back_populates="job_offers")
    skills: Mapped[list["JobSkill"]] = relationship(back_populates="job_offer")

    # Item Embedding
    embedding: Mapped[list[float]] = mapped_column(Vector(384))

    __table_args__ = (
      CheckConstraint("salary_min >= 0", name="ck_salary_min"),
      CheckConstraint("salary_max >= 0", name="ck_salary_max"),
      CheckConstraint("salary_min <= salary_max", name="ck_salary_range"),
    )


class SavedJob(Base):
    __tablename__: str = "saved_job"

    job_offer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("job_offer.id"),
        primary_key=True)
    student_id:   Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("student_profile.id"),
        primary_key=True)
    saved_at:           Mapped[datetime] = mapped_column(
        server_default=func.now())

    student: Mapped["StudentProfile"] = relationship(
        back_populates="saved_jobs")


class ContractType(Base):
    __tablename__: str = "contract_type"

    id:   Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(index=True, unique=True)
