from datetime import UTC, datetime, timedelta

from fastapi import Depends
from httpx import get
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.logo.logo import GetLogoUrl
from app.database import get_db
from app.models import Company, JobOffer, JobOfferImport, Source
from app.settings import settings


def is_alternance_sync_needed(db: Session = Depends(get_db)) -> bool:
    alternance_source: Source | None = db.execute(
        select(Source).where(Source.code == "lba")
    ).scalar_one_or_none()
    if alternance_source is None or alternance_source.last_synced_at is None:
        return True
    return datetime.now(UTC) - alternance_source.last_synced_at >= timedelta(hours=24)


def GetAlternanceData():
    response = get(
        "https://api.apprentissage.beta.gouv.fr/api/job/v1/export",
        headers={"Authorization": f"Bearer {settings.api_key}"},
        timeout=50,
    )
    response.raise_for_status()
    url: str = response.json()["url"]
    dest = get(url, timeout=240)
    dest.raise_for_status()
    return dest.json()


def GetSiren(siret) -> str | None:
    if siret is not None:
        return siret[:9]
    return None


def GetCompanyAlternance(
    workplace: dict,
    existing_company: Company | None = None,
    db: Session = Depends(get_db),
) -> Company:

    company = None
    if existing_company is not None:
        company = existing_company
    else:
        siren = GetSiren(workplace.get("siret"))
        company = db.execute(
            select(Company).where(Company.siren == siren)
        ).scalar_one_or_none()
        name = (
            workplace.get("legal_name")
            or workplace.get("name")
            or workplace.get("brand")
            or "Entreprise non renseignée"
        )
        website = workplace.get("website")
        logo = GetLogoUrl(name, website)
        if company is None:
            company = Company(
                name=name, siren=siren, url_website=website, url_logo=logo
            )
            db.add(company)
            db.flush()
    return company


# fonction a modif, car elle ne prend pas en compte le cas ou une company evolue (nouveau nom ou website different)
# mais en meme temps evite les problemes de prio sur l'info


def alternance_sync_job(
    job: dict, source: Source, db: Session = Depends(get_db)
) -> None:

    external_id = job["identifier"]["id"]
    import_data = db.execute(
        select(JobOfferImport).where(
            JobOfferImport.source_id == source.id,
            JobOfferImport.external_id == external_id,
        )
    ).scalar_one_or_none()
    db_offer = import_data.job_offer if import_data is not None else JobOffer()
    db_offer.company = GetCompanyAlternance(job["workplace"], db_offer.company, db)
    db_offer.title = job["offer"]["title"]
    db_offer.description = job["offer"].get("description")
    db_offer.application_url = job["apply"].get("url")
    contract = job.get("contract") or {}
    start = contract.get("start")
    db_offer.start_date = datetime.fromisoformat(start).date() if start else None
    publication = job.get("publication") or {}
    creation = publication.get("creation")
    expiration = publication.get("expiration")
    db_offer.published_at = datetime.fromisoformat(creation) if creation else None
    db_offer.expires_at = datetime.fromisoformat(expiration) if expiration else None
    db_offer.active = True
    db_offer.closed_at = None
    if import_data is None:
        import_data = JobOfferImport(
            source=source, external_id=external_id, job_offer=db_offer
        )
        db.add(import_data)
    time = datetime.now(UTC)
    import_data.source_url = db_offer.application_url
    import_data.last_seen_at = time
    import_data.last_synced_at = time
    db.flush()


def alternance_sync(db: Session = Depends(get_db)) -> None:
    if not is_alternance_sync_needed(db):
        return

    try:
        alternance_source: Source | None = db.execute(
            select(Source).where(Source.code == "lba")
        ).scalar_one_or_none()
        if alternance_source is None:
            alternance_source = Source(code="lba", name="la bonne alternance")
            db.add(alternance_source)
            db.flush()

        jobs = GetAlternanceData()["jobs"]
        for job in jobs:
            alternance_sync_job(job, alternance_source, db)

        alternance_source.last_synced_at = datetime.now(UTC)
        db.commit()
    except Exception:
        db.rollback()
        raise
