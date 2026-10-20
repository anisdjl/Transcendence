from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer


class Location(Base):
    __tablename__: str = "location"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code_insee: Mapped[str] = mapped_column(unique=True)
    code_postal: Mapped[str | None] = mapped_column(index=True)
    name: Mapped[str] = mapped_column(index=True)
    department_code: Mapped[str] = mapped_column(
        ForeignKey("department.code"), index=True
    )
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 6))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    department: Mapped["Department"] = relationship(back_populates="locations")
    job_offers: Mapped[list["JobOffer"]] = relationship(back_populates="location")

    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_location_latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_location_longitude"),
        CheckConstraint(
            "(latitude IS NULL) = (longitude IS NULL)",
            name="ck_location_coordinates_pair",
        ),
    )


class Region(Base):
    __tablename__: str = "region"

    code: Mapped[str] = mapped_column(primary_key=True, unique=True)
    name: Mapped[str] = mapped_column()

    departments: Mapped[list["Department"]] = relationship(back_populates="region")


class Department(Base):
    __tablename__: str = "department"

    code: Mapped[str] = mapped_column(primary_key=True, unique=True)
    name: Mapped[str] = mapped_column()
    region_code: Mapped[str] = mapped_column(ForeignKey("region.code"), index=True)

    region: Mapped["Region"] = relationship(back_populates="departments")
    locations: Mapped[list["Location"]] = relationship(back_populates="department")
