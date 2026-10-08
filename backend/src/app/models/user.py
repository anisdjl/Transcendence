from datetime import datetime
from pgvector.sqlalchemy import Vector
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql.sqltypes import BigInteger
from app.base import Base


class User(Base):
    __tablename__: str = "user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    login: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    role: Mapped[str] = mapped_column(index=True)
    # password_hash : Mapped[str] = mapped_column()
    # # À définir selon la méthode de connexion.
    status: Mapped[str] = mapped_column(default="offline")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now())

    embedding: Mapped[list[float]] = mapped_column(Vector(384))
