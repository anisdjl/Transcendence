from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..dependencies import get_current_user, get_db
from ..models import Company, User
from ..schemas.company import CompanyOut
import json
from pathlib import Path
from sqlalchemy.dialects.postgresql import insert
from app.database import session_local

router = APIRouter(prefix="/api", tags=["companies"])


@router.get("/companies", response_model=list[CompanyOut])
def get_companies(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return db.scalars(select(Company).order_by(Company.name)).all()

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "companies.json"


def seed_companies() -> None:
    if not DATA_FILE.exists():
        print(f"[SEED] file not found: {DATA_FILE}")
        return

    with session_local() as db:
        existing = db.execute(select(Company.id).limit(1)).scalar_one_or_none()
        if existing is not None:
            return

        with open(DATA_FILE, "r", encoding="utf-8") as f:
            companies = json.load(f)
        
        for item in companies:
            stmt = insert(Company).values(
                name=item["name"],
                siren=item["siren"],
                url_website=item.get("url_website"),
                url_logo=item.get("url_logo")
            ).on_conflict_do_nothing(index_elements=["siren"])
                
            db.execute(stmt)
        db.commit()
        print(f"[SEED] {len(companies)} company loaded successfully")