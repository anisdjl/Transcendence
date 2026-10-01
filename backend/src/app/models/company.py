from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer


class Company(Base):
    __tablename__: str = "company"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(index=True)
    url_website: Mapped[str | None] = mapped_column()

    job_offers: Mapped[list["JobOffer"]] = relationship(back_populates="company")
