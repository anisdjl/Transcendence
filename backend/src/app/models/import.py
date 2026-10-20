# Loaded through importlib because "import" is a Python keyword.
# ruff: noqa: N999

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.base import Base

if TYPE_CHECKING:
    from app.models.job import JobOffer


class JobOfferImport(Base):
    __tablename__ = "job_offer_import"

    job_offer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("job_offer.id", ondelete="CASCADE"), primary_key=True
    )
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("source.id"))
    external_id: Mapped[str] = mapped_column()
    source_url: Mapped[str | None] = mapped_column()
    # content_hash: Mapped[str | None] = mapped_column(String(64)) for opti, optional
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    job_offer: Mapped["JobOffer"] = relationship(back_populates="import_data")
    source: Mapped["Source"] = relationship(back_populates="offer_imports")

    __table_args__ = (
        UniqueConstraint(
            "source_id", "external_id", name="uq_job_offer_import_source_external_id"
        ),
        Index("ix_job_offer_import_source_last_seen_at", "source_id", "last_seen_at"),
    )


class Source(Base):
    __tablename__ = "source"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()

    last_sync_attempt_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_export_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Fingerprint of the filters, covered providers and mapping version.
    sync_scope_hash: Mapped[str | None] = mapped_column(String(64))
    sync_status: Mapped[str] = mapped_column(
        default="idle", server_default=text("'idle'")
    )
    last_sync_error: Mapped[str | None] = mapped_column(Text)

    offer_imports: Mapped[list["JobOfferImport"]] = relationship(back_populates="source")

    __table_args__ = (
        CheckConstraint(
            "sync_status IN ('idle', 'running', 'success', 'failed')",
            name="ck_source_sync_status",
        ),
    )
