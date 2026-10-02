"""Base déclarative commune aux modèles, indépendante de la connexion SQL."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
