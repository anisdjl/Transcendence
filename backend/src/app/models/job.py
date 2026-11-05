from datetime import date, datetime
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base
from app.models.enums import RemoteLevelEnum

if TYPE_CHECKING:
    from app.models import JobOfferImport
    from app.models.company import Company, JobRole
    from app.models.experience import Experience
    from app.models.interaction import StudentOfferInteraction
    from app.models.location import Location
    from app.models.skill import JobSkill


class JobOffer(Base):
    __tablename__: str = "job_offer"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    company_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("company.id"), index=True
    )
    submitted_by_user_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("user.id", ondelete="SET NULL"), index=True
    )
    location_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("location.id"), index=True
    )
    job_role_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("job_role.id"), index=True
    )
    contract_type_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("contract_type.id"), index=True
    )
    experience_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("experience.id"), index=True
    )

    title: Mapped[str] = mapped_column()
    description: Mapped[str] = mapped_column()
    # Value of RemoteLevelEnum
    remote_level: Mapped[int | None] = mapped_column()
    application_url: Mapped[str] = mapped_column()
    start_date: Mapped[date] = mapped_column()
    salary_min: Mapped[int | None] = mapped_column()
    salary_max: Mapped[int | None] = mapped_column()
    active: Mapped[bool] = mapped_column(default=True, server_default=true())
    is_confirmed: Mapped[bool] = mapped_column(default=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Item Embedding
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    # embedding_hash: Mapped[str | None] = mapped_column(String(64)) for opti, optional

    company: Mapped["Company"] = relationship("Company", back_populates="job_offers")
    import_data: Mapped["JobOfferImport | None"] = relationship(
        back_populates="job_offer",
        cascade="all, delete-orphan",
        single_parent=True,
        passive_deletes=True,
    )
    experience: Mapped["Experience | None"] = relationship(back_populates="job_offers")
    contract_type: Mapped["ContractType | None"] = relationship()
    job_role: Mapped["JobRole | None"] = relationship(back_populates="job_offers")
    location: Mapped["Location | None"] = relationship(back_populates="job_offers")
    skills: Mapped[list["JobSkill"]] = relationship(
        back_populates="job_offer", cascade="all, delete-orphan", passive_deletes=True
    )

    # Interactions
    interactions: Mapped[list["StudentOfferInteraction"]] = relationship(
        back_populates="job_offer",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        Index("ix_job_offer_active_expires_at", "active", "expires_at"),
        CheckConstraint(
            "active = (closed_at IS NULL)", name="ck_job_offer_active_closed_at"
        ),
        CheckConstraint("salary_min >= 0", name="ck_salary_min"),
        CheckConstraint("salary_max >= 0", name="ck_salary_max"),
        CheckConstraint("salary_min <= salary_max", name="ck_salary_range"),
        CheckConstraint(
            "remote_level IN ("
            + ", ".join(str(level.value) for level in RemoteLevelEnum)
            + ")",
            name="ck_job_offer_remote_level",
        ),
    )


Index(
    "hnsw_cosine_idx",
    JobOffer.embedding,
    postgresql_using="hnsw",
    postgresql_ops={"embedding": "vector_cosine_ops"},
    postgresql_with={"m": 32, "ef_construction": 200},
)


class ContractType(Base):
    __tablename__: str = "contract_type"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(index=True, unique=True)
