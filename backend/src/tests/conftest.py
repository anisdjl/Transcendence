import json
from pathlib import Path
import pytest

DATA_DIR = Path(__file__).parent / "data"


def load_json(name: str) -> list[dict]:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def students_data() -> list[dict]:
    return load_json("students.json")


@pytest.fixture(scope="session")
def job_offers_data() -> list[dict]:
    return load_json("job_offers.json")


@pytest.fixture(scope="session")
def skills_data() -> list[dict]:
    return load_json("skills.json")


@pytest.fixture(scope="session")
def student_skills_data() -> list[dict]:
    return load_json("student_skills.json")


@pytest.fixture(scope="session")
def job_skills_data() -> list[dict]:
    return load_json("job_skills.json")
