"""
Shared helpers for job offers.
"""

from sqlalchemy.orm import joinedload, selectinload

from app.models import JobOffer, JobSkill


def job_offer_out_options(entity=JobOffer):
    """Loader options that load all the data that JobOfferOut needs."""
    return (
        joinedload(entity.company, innerjoin=True),
        joinedload(entity.location),
        joinedload(entity.contract_type),
        joinedload(entity.job_role),
        joinedload(entity.experience),
        selectinload(entity.skills).joinedload(JobSkill.skill),
    )
