from importlib import import_module

from app.base import Base
from app.models.company import Company, JobRole
from app.models.event import AppliedJob, Event, SavedJob
from app.models.experience import Experience
from app.models.job import ContractType, JobOffer
from app.models.location import Department, Location, Region
from backend.src.app.models.interaction import StudentOfferInteraction
from app.models.skill import JobSkill, Skill, StudentSkill
from app.models.student import StudentProfile
from app.models.student_contract_type import StudentContractType
from app.models.student_education import Education
from app.models.student_location import StudentLocationPreference
from app.models.student_work_experience import WorkExperience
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
    "Education",
    "Event",
    "Experience",
    "JobOffer",
    "JobOfferImport",
    "JobRole",
    "JobSkill",
    "Location",
    "Region",
    "SavedJob",
    "StudentOfferInteraction",
    "Skill",
    "Source",
    "StudentContractType",
    "StudentLocationPreference",
    "StudentProfile",
    "StudentSkill",
    "User",
    "WorkExperience"
)
