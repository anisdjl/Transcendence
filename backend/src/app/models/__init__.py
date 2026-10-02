"""Modèles SQLAlchemy enregistrés dans Base.metadata à l'import du paquet."""

from app.base import Base
from app.models.catalog import JobRole, Sector, Source
from app.models.company import Company
from app.models.job import ContractType, JobOffer
from app.models.skill import JobSkill, Skill, StudentSkill
from app.models.student import StudentProfile
from app.models.user import User

__all__ = (
    "Base",
    "Company",
    "ContractType",
    "JobOffer",
    "JobRole",
    "JobSkill",
    "Sector",
    "Skill",
    "Source",
    "StudentProfile",
    "StudentSkill",
    "User",
)
