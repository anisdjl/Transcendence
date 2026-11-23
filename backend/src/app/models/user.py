from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class User(Base):
    __tablename__: str = "user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    login: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    profile_picture: Mapped[str | None] = mapped_column()
    role: Mapped[str] = mapped_column(index=True)
    password_hash: Mapped[str | None] = mapped_column()
    a2f: Mapped[str | None] = mapped_column()
    is_a2f_enabled: Mapped[bool] = mapped_column(default=False)
    status: Mapped[str] = mapped_column(default="offline")
    student_profile: Mapped["StudentProfile | None"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "(is_a2f_enabled = FALSE) OR (a2f IS NOT NULL)",
            name="ck_a2f",
        ),
    )

    @property
    def has_password(self) -> bool:
        return self.password_hash is not None
