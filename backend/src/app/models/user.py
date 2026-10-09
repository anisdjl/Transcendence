from datetime import datetime
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import BigInteger

from app.base import Base

if TYPE_CHECKING:
    from app.models.student import StudentProfile


class User(Base):
    __tablename__: str = "user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    first_name: Mapped[str] = mapped_column()
    last_name: Mapped[str] = mapped_column()
    login: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    role: Mapped[str] = mapped_column(index=True)
    password_hash: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column(default="offline")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )

    embedding: Mapped[list[float]] = mapped_column(Vector(384))

    student_profile: Mapped["StudentProfile | None"] = relationship(
        back_populates="user"
    )
