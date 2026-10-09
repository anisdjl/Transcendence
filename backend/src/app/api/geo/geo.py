from app.database import session_local
from app.models.location import Location, Region, Department
import httpx
from sqlalchemy import select

def table_is_empty(model) -> bool:
    with session_local() as session:
        result = session.execute(select(model).limit(1)).scalar_one_or_none()
    return result is None

def get_geo_data(name_data: str, params: dict | None = None) -> list[dict]:
    response = httpx.get(f"https://geo.api.gouv.fr/{name_data}",
        params={"zone": "metro,drom,com", **(params or {})}, timeout=30.0)
    response.raise_for_status()
    return response.json()


def generate_locations() -> None:
    if (not table_is_empty(Location) and not table_is_empty(Region)
        and not table_is_empty(Department)):
        return
    fields = {
        "fields": (
            "nom,"
            "code,"
            "codesPostaux,"
            "codeDepartement,"
            "centre"
        ),
        "type":"commune-actuelle,arrondissement-municipal"
    }
    regions_data = get_geo_data("regions")
    departments_data = get_geo_data("departements")
    communes_data: list[dict] = get_geo_data("communes", fields)

    with session_local() as session:
        regions = []
        for data in regions_data:
            region = Region(code=data["code"], name=data["nom"])
            regions.append(region)

        session.add_all(regions)
        session.flush()

        departments = []
        for data in departments_data:
            department = Department(code=data["code"], name=data["nom"]
                , region_code= data["codeRegion"])
            departments.append(department)
        session.add_all(departments)
        session.flush()

        communes = []
        for data in communes_data:
            centre = data.get("centre")
            if centre is not None:
                longitude, latitude = centre["coordinates"]
            else:
                longitude = None
                latitude = None
            commune = Location(
                code_insee=data["code"],
                code_postal= data["codesPostaux"][0] if data["codesPostaux"] else None,
                name=data["nom"],
                longitude=longitude,
                latitude=latitude,
                department_code=data["codeDepartement"],
            )
            communes.append(commune)
            
        session.add_all(communes)
        session.commit()
