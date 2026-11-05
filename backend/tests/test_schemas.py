"""
Tests des schemas pydantic : validation des entrées, sans passer par les routes.
"""

from datetime import UTC, date, datetime, timedelta

import pytest
from app.schemas.common import Period, check_dates
from app.schemas.interaction import StudentOfferInteractionUpdate
from app.schemas.offers import JobOfferIn, JobOfferUpdate
from app.schemas.student import StudentProfileUpdate
from app.schemas.student_education import EducationIn, EducationUpdate
from app.schemas.student_location import LocationPreferenceIn
from app.schemas.student_work_experience import WorkExperienceIn, WorkExperienceUpdate
from app.schemas.users import UserUpdate
from pydantic import ValidationError


def now() -> datetime:
    return datetime.now(UTC)


# ==========================================
# 1. Periodes (Period, EducationIn, WorkExperienceIn)
# ==========================================

PERIOD_SCHEMAS = [
    pytest.param(Period, {}, id="period"),
    pytest.param(EducationIn, {"title": "Master"}, id="education"),
    pytest.param(WorkExperienceIn, {"title": "Stage"}, id="work_experience"),
]


@pytest.mark.parametrize(("schema", "required"), PERIOD_SCHEMAS)
def test_period_accepts_start_before_end(schema, required):
    item = schema(**required, start_date="2024-01-01", end_date="2024-06-01")
    assert item.start_date == date(2024, 1, 1)
    assert item.end_date == date(2024, 6, 1)


@pytest.mark.parametrize(("schema", "required"), PERIOD_SCHEMAS)
def test_period_accepts_same_day(schema, required):
    item = schema(**required, start_date="2024-01-01", end_date="2024-01-01")
    assert item.start_date == item.end_date


@pytest.mark.parametrize(("schema", "required"), PERIOD_SCHEMAS)
def test_period_rejects_start_after_end(schema, required):
    with pytest.raises(ValidationError, match="start_date must be before end_date"):
        schema(**required, start_date="2024-06-01", end_date="2024-01-01")


@pytest.mark.parametrize(("schema", "required"), PERIOD_SCHEMAS)
@pytest.mark.parametrize(
    "dates",
    [{}, {"start_date": "2024-01-01"}, {"end_date": "2024-01-01"}],
    ids=["no_date", "start_only", "end_only"],
)
def test_period_dates_are_optional(schema, required, dates):
    assert schema(**required, **dates)


@pytest.mark.parametrize(("schema", "required"), PERIOD_SCHEMAS)
def test_period_rejects_unknown_field(schema, required):
    with pytest.raises(ValidationError):
        schema(**required, unknown="x")


def test_check_dates_ignores_missing_dates():
    assert check_dates(None, date(2024, 1, 1)) is None
    assert check_dates(date(2024, 1, 1), None) is None


# ==========================================
# 2. Formations et experiences
# ==========================================


@pytest.mark.parametrize("schema", [EducationIn, WorkExperienceIn])
def test_title_is_required(schema):
    with pytest.raises(ValidationError):
        schema()


@pytest.mark.parametrize("schema", [EducationIn, WorkExperienceIn])
@pytest.mark.parametrize(
    "title", ["", "   ", "x" * 121], ids=["empty", "blank", "too_long"]
)
def test_invalid_title_is_rejected(schema, title):
    with pytest.raises(ValidationError):
        schema(title=title)


@pytest.mark.parametrize("schema", [EducationIn, WorkExperienceIn])
def test_title_accepts_max_length_and_strips_spaces(schema):
    assert schema(title="x" * 120).title == "x" * 120
    assert schema(title="  Master  ").title == "Master"


@pytest.mark.parametrize("schema", [EducationIn, WorkExperienceIn])
def test_description_max_length(schema):
    assert schema(title="t", description="x" * 1000)
    with pytest.raises(ValidationError):
        schema(title="t", description="x" * 1001)


@pytest.mark.parametrize("schema", [EducationUpdate, WorkExperienceUpdate])
def test_update_is_partial(schema):
    update = schema(end_date="2024-01-01")
    assert update.model_dump(exclude_unset=True) == {"end_date": date(2024, 1, 1)}


@pytest.mark.parametrize("schema", [EducationUpdate, WorkExperienceUpdate])
def test_update_rejects_unknown_field(schema):
    with pytest.raises(ValidationError):
        schema(student_id=2)


# ==========================================
# 3. StudentProfileUpdate
# ==========================================


def test_profile_update_is_partial():
    update = StudentProfileUpdate(bio="Bonjour")
    assert update.model_dump(exclude_unset=True) == {"bio": "Bonjour"}


def test_profile_update_keeps_explicit_null():
    update = StudentProfileUpdate(bio=None)
    assert update.model_dump(exclude_unset=True) == {"bio": None}


def test_profile_update_strips_spaces():
    assert StudentProfileUpdate(first_name="  Ada  ").first_name == "Ada"


@pytest.mark.parametrize(
    "payload",
    [
        {"first_name": ""},
        {"first_name": "   "},
        {"last_name": "x" * 121},
        {"bio": "x" * 501},
        {"min_salary": -1},
        {"phone": "pas un numero"},
        {"desired_roles": [""]},
        {"accepted_remote_levels": [3]},
        {"skill_ids": ["abc"]},
        {"level": 21},
        {"cursus": False},
        {"campus": "Paris"},
    ],
    ids=[
        "empty_first_name",
        "blank_first_name",
        "too_long_last_name",
        "too_long_bio",
        "negative_salary",
        "invalid_phone",
        "empty_role",
        "unknown_remote_level",
        "invalid_skill_id",
        "level_is_read_only",
        "cursus_is_read_only",
        "campus_is_read_only",
    ],
)
def test_profile_update_rejects_invalid_payload(payload):
    with pytest.raises(ValidationError):
        StudentProfileUpdate(**payload)


def test_profile_update_accepts_limits():
    update = StudentProfileUpdate(
        bio="x" * 500,
        min_salary=0,
        phone="+33612345678",
        accepted_remote_levels=[0, 1, 2],
        desired_roles=[],
    )
    assert update.min_salary == 0
    assert update.phone is not None
    assert [int(level) for level in update.accepted_remote_levels] == [0, 1, 2]


# ==========================================
# 4. LocationPreferenceIn
# ==========================================


def test_location_preference_only_requires_country():
    location = LocationPreferenceIn(country_code="FR")
    assert location.country_code == "FR"
    assert location.location_id is None


def test_location_preference_strips_spaces():
    assert LocationPreferenceIn(country_code=" FR ").country_code == "FR"


@pytest.mark.parametrize("country_code", ["", "fr", "F", "FRA", "F1"])
def test_location_preference_rejects_invalid_country(country_code):
    with pytest.raises(ValidationError):
        LocationPreferenceIn(country_code=country_code)


def test_location_preference_rejects_unknown_field():
    with pytest.raises(ValidationError):
        LocationPreferenceIn(country_code="FR", city="Paris")


# ==========================================
# 5. UserUpdate
# ==========================================


def test_user_update_accepts_nested_student_update():
    update = UserUpdate(
        email="new@example.com", student_update={"bio": "Bonjour"}
    )
    assert update.email == "new@example.com"
    assert update.student_update.bio == "Bonjour"


def test_user_update_keeps_explicit_null_email():
    assert UserUpdate(email=None).model_dump(exclude_unset=True) == {"email": None}


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "pas-un-email"},
        {"role": "staff"},
        {"student_update": {"level": 21}},
    ],
    ids=["invalid_email", "unknown_field", "unknown_nested_field"],
)
def test_user_update_rejects_invalid_payload(payload):
    with pytest.raises(ValidationError):
        UserUpdate(**payload)


# ==========================================
# 6. StudentOfferInteractionUpdate
# ==========================================

INTERACTION_STATES = [
    "clicked_at",
    "viewed_10s_at",
    "saved_at",
    "site_visited_at",
    "applied_at",
    "masked_at",
]


def test_interaction_requires_offer_id():
    with pytest.raises(ValidationError):
        StudentOfferInteractionUpdate(saved_at=now())


def test_interaction_absent_fields_are_not_set():
    update = StudentOfferInteractionUpdate(job_offer_id=1)
    assert update.model_dump(exclude_unset=True) == {"job_offer_id": 1}


@pytest.mark.parametrize("state", INTERACTION_STATES)
def test_interaction_distinguishes_absent_from_none(state):
    update = StudentOfferInteractionUpdate(job_offer_id=1, **{state: None})
    assert update.model_dump(exclude_unset=True) == {"job_offer_id": 1, state: None}


@pytest.mark.parametrize("state", INTERACTION_STATES)
def test_interaction_accepts_past_date(state):
    date_sent = now() - timedelta(days=1)
    update = StudentOfferInteractionUpdate(job_offer_id=1, **{state: date_sent})
    assert getattr(update, state) == date_sent


@pytest.mark.parametrize("state", INTERACTION_STATES)
def test_interaction_rejects_date_without_timezone(state):
    with pytest.raises(ValidationError):
        StudentOfferInteractionUpdate(
            job_offer_id=1, **{state: "2026-01-01T10:00:00"}
        )


def test_interaction_tolerates_client_clock_slightly_ahead():
    date_sent = now() + timedelta(seconds=30)
    assert StudentOfferInteractionUpdate(job_offer_id=1, saved_at=date_sent)


@pytest.mark.parametrize("state", INTERACTION_STATES)
def test_interaction_rejects_future_date(state):
    with pytest.raises(ValidationError, match="current date time"):
        StudentOfferInteractionUpdate(
            job_offer_id=1, **{state: now() + timedelta(minutes=2)}
        )


# ==========================================
# 7. JobOfferIn et JobOfferUpdate
# ==========================================


def offer_payload(**overrides) -> dict:
    return {
        "company": {"id": 1, "name": "Test Company"},
        "title": "Developpeur",
        "description": "Une offre",
        "application_url": "https://example.com/apply",
        "start_date": now() + timedelta(days=30),
        **overrides,
    }


def test_offer_accepts_valid_payload():
    offer = JobOfferIn(**offer_payload())
    assert offer.company.id == 1
    assert offer.location is None
    assert offer.skills == []
    assert offer.remote_level is None


def test_offer_references_keep_only_the_id():
    offer = JobOfferIn(
        **offer_payload(
            location={"id": 2, "name": "Paris", "department_code": "75"},
            skills=[{"skill": {"id": 3, "name": "Python", "slug": "python"}}],
        )
    )
    assert offer.location.model_dump() == {"id": 2}
    assert offer.skills[0].skill.model_dump() == {"id": 3}
    assert offer.skills[0].is_necessary is False


@pytest.mark.parametrize(
    "field",
    [
        "company_id",
        "skill_ids",
        "active",
        "is_confirmed",
        "submitted_by_user_id",
        "published_at",
        "closed_at",
        "created_at",
        "updated_at",
    ],
)
def test_offer_rejects_server_and_legacy_fields(field):
    with pytest.raises(ValidationError):
        JobOfferIn(**offer_payload(**{field: None}))


@pytest.mark.parametrize("field", ["salary_min", "salary_max"])
def test_offer_salary_can_be_alone(field):
    assert JobOfferIn(**offer_payload(**{field: 30000}))


def test_offer_accepts_equal_salaries():
    assert JobOfferIn(**offer_payload(salary_min=30000, salary_max=30000))


def test_offer_rejects_salary_max_below_min():
    with pytest.raises(ValidationError, match="salary_max"):
        JobOfferIn(**offer_payload(salary_min=40000, salary_max=30000))


@pytest.mark.parametrize("remote_level", [0, 1, 2])
def test_offer_accepts_known_remote_level(remote_level):
    assert JobOfferIn(**offer_payload(remote_level=remote_level))


def test_offer_title_and_description_accept_max_length():
    assert JobOfferIn(**offer_payload(title="x" * 120, description="x" * 2000))


@pytest.mark.parametrize(
    "overrides",
    [
        {"start_date": now() - timedelta(days=1)},
        {"remote_level": 3},
        {"application_url": "pas-une-url"},
        {"title": ""},
        {"title": "x" * 121},
        {"description": ""},
        {"description": "x" * 2001},
        {"salary_min": -1},
        {"salary_max": -1},
        {"expires_at": now() - timedelta(days=1)},
        {"company": {"name": "Sans id"}},
    ],
    ids=[
        "past_start_date",
        "unknown_remote_level",
        "invalid_url",
        "empty_title",
        "too_long_title",
        "empty_description",
        "too_long_description",
        "negative_salary_min",
        "negative_salary_max",
        "past_expires_at",
        "reference_without_id",
    ],
)
def test_offer_rejects_invalid_payload(overrides):
    with pytest.raises(ValidationError):
        JobOfferIn(**offer_payload(**overrides))


@pytest.mark.parametrize(
    "field",
    ["company", "title", "description", "application_url", "start_date"],
)
def test_offer_rejects_missing_required_field(field):
    payload = offer_payload()
    del payload[field]
    with pytest.raises(ValidationError):
        JobOfferIn(**payload)


def test_offer_update_only_accepts_is_confirmed():
    assert JobOfferUpdate(is_confirmed=True).is_confirmed is True
    with pytest.raises(ValidationError):
        JobOfferUpdate(is_confirmed=True, title="x")
