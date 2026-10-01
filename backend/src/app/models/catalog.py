"""Référentiels minimaux déjà utilisés par les offres."""

from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.base import Base


class Source(Base):
    __tablename__ = "source"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()


class JobRole(Base):
    __tablename__ = "job_role"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()


class Sector(Base):
    __tablename__ = "sector"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()
