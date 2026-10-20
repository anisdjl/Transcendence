from importlib import import_module

from app.base import Base
from app.models.company import Company, JobRole, Sector, Source
from app.models.event import AppliedJob, Event, SavedJob
from app.models.experience import Experience
from app.models.job import ContractType, JobOffer
from app.models.location import Department, Location, Region
from app.models.skill import JobSkill, Skill, StudentSkill
from app.models.student import StudentProfile
from app.models.user import User

_import_models = import_module("app.models.import")
JobOfferImport = _import_models.JobOfferImport
Source = _import_models.Source

__all__ = (
    "AppliedJob",
    "Base",
    "Company",
    "ContractType",
    "Department",
    "Event",
    "Experience",
    "JobOffer",
    "JobOfferImport",
    "JobRole",
    "JobSkill",
    "Location",
    "Region",
    "SavedJob",
    "Sector",
    "Skill",
    "Source",
    "StudentProfile",
    "StudentSkill",
    "User",
)
