"""
Tests des routes /api/profile.
"""

from collections import namedtuple
from datetime import date

import pytest
from sqlalchemy import select

from app.models import ContractType, Education, Location, Skill, WorkExperience
from app.routers.auth import create_access_token

PROFILE_URL = "/api/profile"
EDIT_URL = "/api/profile/edit"

Resource = namedtuple("Resource", ["url", "model", "relation", "optional_field"])

RESOURCES = [
    pytest.param(
        Resource(f"{PROFILE_URL}/education", Education, "education", "degree"),
        id="education",
    ),
    pytest.param(
        Resource(
            f"{PROFILE_URL}/work-experiences",
            WorkExperience,
            "work_experiences",
            "organization",
        ),
        id="work_experiences",
    ),
]


@pytest.fixture
def student_client(client, auth_cookies):
    client.cookies.set("access_token", auth_cookies["access_token"])
    return client


@pytest.fixture
def staff_client(client, staff_cookies):
    client.cookies.set("access_token", staff_cookies["access_token"])
    return client


@pytest.fixture(params=RESOURCES)
def resource(request):
    return request.param


def edit_profile(client, **student_update):
    return client.patch(EDIT_URL, json={"student_update": student_update})


def make_item(db_session, resource, owner, **fields):
    """Ajoute directement en base une formation ou une expérience à owner."""
    item = resource.model(
        student_id=owner.student_profile.id,
        **{"title": "Titre initial", **fields},
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    return item


# ==========================================
# 1. Authentification
# ==========================================

STUDENT_ROUTES = [
    (method, f"{PROFILE_URL}/{path}")
    for path in ("education", "work-experiences")
    for method in ("GET", "POST")
] + [
    (method, f"{PROFILE_URL}/{path}/1")
    for path in ("education", "work-experiences")
    for method in ("PATCH", "DELETE")
]
ALL_ROUTES = [("GET", PROFILE_URL), ("PATCH", EDIT_URL), *STUDENT_ROUTES]


def send(client, method, url):
    body = {} if method in ("POST", "PATCH") else None
    return client.request(method, url, json=body)


@pytest.mark.parametrize(("method", "url"), ALL_ROUTES)
def test_routes_reject_missing_cookie(client, method, url):
    assert send(client, method, url).status_code == 401


@pytest.mark.parametrize(("method", "url"), ALL_ROUTES)
def test_routes_reject_invalid_token(client, method, url):
    client.cookies.set("access_token", "jeton-invalide")
    assert send(client, method, url).status_code == 401


def test_profile_rejects_token_of_unknown_user(client):
    client.cookies.set("access_token", create_access_token(data={"sub": "999999"}))
    assert client.get(PROFILE_URL).status_code == 401


@pytest.mark.parametrize(("method", "url"), STUDENT_ROUTES)
def test_student_routes_reject_staff(staff_client, method, url):
    assert send(staff_client, method, url).status_code == 403


# ==========================================
# 2. GET /profile
# ==========================================


def test_get_profile_as_student(student_client, test_user):
    response = student_client.get(PROFILE_URL)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_user.id
    assert data["login"] == test_user.login
    assert data["student_profile"]["first_name"] == "Test"
    assert data["student_profile"]["skills"] == []


def test_get_profile_as_staff(staff_client, staff_user):
    response = staff_client.get(PROFILE_URL)

    assert response.status_code == 200
    assert response.json()["id"] == staff_user.id
    assert response.json()["student_profile"] is None


def test_get_profile_does_not_expose_secrets(student_client):
    data = student_client.get(PROFILE_URL).json()

    assert "password_hash" not in data
    assert "a2f" not in data


# ==========================================
# 3. PATCH /profile/edit : email et compte
# ==========================================


def test_edit_email(student_client, test_user, db_session):
    response = student_client.patch(EDIT_URL, json={"email": "new@example.com"})

    assert response.status_code == 200
    assert response.json()["email"] == "new@example.com"
    db_session.refresh(test_user)
    assert test_user.email == "new@example.com"


def test_edit_same_email_is_accepted(student_client, test_user):
    response = student_client.patch(EDIT_URL, json={"email": test_user.email})

    assert response.status_code == 200


def test_edit_email_already_used(student_client, test_user, other_student):
    response = student_client.patch(EDIT_URL, json={"email": other_student.email})

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already used"


def test_edit_null_email(student_client):
    response = student_client.patch(EDIT_URL, json={"email": None})

    assert response.status_code == 400


def test_edit_invalid_email(student_client):
    response = student_client.patch(EDIT_URL, json={"email": "pas-un-email"})

    assert response.status_code == 422


def test_edit_rejects_unknown_field(student_client):
    response = student_client.patch(EDIT_URL, json={"role": "staff"})

    assert response.status_code == 422


def test_edit_empty_body_changes_nothing(student_client, test_user):
    response = student_client.patch(EDIT_URL, json={})

    assert response.status_code == 200
    assert response.json()["email"] == test_user.email


def test_edit_null_student_update_changes_nothing(student_client, ml_model):
    response = student_client.patch(EDIT_URL, json={"student_update": None})

    assert response.status_code == 200
    assert ml_model.calls == []


def test_staff_can_edit_email(staff_client):
    response = staff_client.patch(EDIT_URL, json={"email": "new-staff@example.com"})

    assert response.status_code == 200
    assert response.json()["email"] == "new-staff@example.com"


def test_staff_cannot_send_student_update(staff_client, staff_user, db_session):
    response = staff_client.patch(
        EDIT_URL,
        json={"email": "new-staff@example.com", "student_update": {"bio": "x"}},
    )

    assert response.status_code == 400
    db_session.refresh(staff_user)
    assert staff_user.email == "staff@example.com"


def test_failed_edit_keeps_email(student_client, test_user, db_session):
    response = student_client.patch(
        EDIT_URL,
        json={"email": "new@example.com", "student_update": {"skill_ids": [999999]}},
    )

    assert response.status_code == 422
    # get_db ferme la session en production, ce qui annule la modification
    db_session.rollback()
    db_session.refresh(test_user)
    assert test_user.email == "test@example.com"


# ==========================================
# 4. PATCH /profile/edit : champs du profil
# ==========================================


def test_edit_simple_fields(student_client):
    response = edit_profile(
        student_client,
        first_name="  Ada  ",
        bio="Bonjour",
        min_salary=30000,
        phone="+33612345678",
        desired_roles=["Backend"],
    )

    assert response.status_code == 200
    profile = response.json()["student_profile"]
    assert profile["first_name"] == "Ada"
    assert profile["bio"] == "Bonjour"
    assert profile["min_salary"] == 30000
    assert profile["phone"] is not None
    assert profile["desired_roles"] == ["Backend"]


def test_edit_leaves_absent_fields_untouched(student_client):
    edit_profile(student_client, bio="Bonjour")

    response = edit_profile(student_client, min_salary=30000)

    assert response.json()["student_profile"]["bio"] == "Bonjour"


@pytest.mark.parametrize(
    ("field", "value"),
    [("bio", "Bonjour"), ("phone", "+33612345678"), ("min_salary", 30000)],
)
def test_edit_nullable_field_can_be_cleared(student_client, field, value):
    edit_profile(student_client, **{field: value})

    response = edit_profile(student_client, **{field: None})

    assert response.status_code == 200
    assert response.json()["student_profile"][field] is None


@pytest.mark.parametrize(
    "field",
    [
        "first_name",
        "last_name",
        "desired_roles",
        "accepted_remote_levels",
        "skill_ids",
        "contract_type_ids",
        "location_preferences",
    ],
)
def test_edit_rejects_null_on_non_nullable_field(student_client, field):
    response = edit_profile(student_client, **{field: None})

    assert response.status_code == 400
    assert field in response.json()["detail"]


def test_edit_lists_all_null_fields(student_client):
    response = edit_profile(student_client, last_name=None, first_name=None)

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot be set to null: first_name, last_name"


def test_edit_rejects_read_only_field(student_client):
    assert edit_profile(student_client, level=21).status_code == 422


def test_edit_sorts_and_deduplicates_remote_levels(student_client):
    response = edit_profile(student_client, accepted_remote_levels=[2, 0, 2])

    assert response.status_code == 200
    assert response.json()["student_profile"]["accepted_remote_levels"] == [0, 2]


def test_edit_empties_remote_levels(student_client):
    edit_profile(student_client, accepted_remote_levels=[1])

    response = edit_profile(student_client, accepted_remote_levels=[])

    assert response.json()["student_profile"]["accepted_remote_levels"] == []


# ==========================================
# 5. PATCH /profile/edit : skills et types de contrat
# ==========================================


def make_skills(db_session) -> list[int]:
    items = [Skill(name="Python", slug="python"), Skill(name="SQL", slug="sql")]
    db_session.add_all(items)
    db_session.commit()
    return [item.id for item in items]


def make_contract_types(db_session) -> list[int]:
    items = [ContractType(name="Stage"), ContractType(name="Alternance")]
    db_session.add_all(items)
    db_session.commit()
    return [item.id for item in items]


RELATIONS = [
    pytest.param("skill_ids", "skills", "skill", make_skills, id="skills"),
    pytest.param(
        "contract_type_ids",
        "contract_types",
        "contract_type",
        make_contract_types,
        id="contract_types",
    ),
]


def relation_ids(response, relation: str, key: str) -> list[int]:
    rows = response.json()["student_profile"][relation]
    return sorted(row[key]["id"] for row in rows)


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_sets_relation(student_client, db_session, field, relation, key, make_rows):
    first, second = make_rows(db_session)

    response = edit_profile(student_client, **{field: [first, second]})

    assert response.status_code == 200
    assert relation_ids(response, relation, key) == sorted([first, second])


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_replaces_relation(
    student_client, db_session, field, relation, key, make_rows
):
    first, second = make_rows(db_session)
    edit_profile(student_client, **{field: [first]})

    response = edit_profile(student_client, **{field: [second]})

    assert response.status_code == 200
    assert relation_ids(response, relation, key) == [second]


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_keeps_existing_relation_row(
    student_client, db_session, field, relation, key, make_rows
):
    first, second = make_rows(db_session)
    edit_profile(student_client, **{field: [first]})

    response = edit_profile(student_client, **{field: [first, second]})

    assert response.status_code == 200
    assert relation_ids(response, relation, key) == sorted([first, second])


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_deduplicates_relation_ids(
    student_client, db_session, field, relation, key, make_rows
):
    first, _ = make_rows(db_session)

    response = edit_profile(student_client, **{field: [first, first]})

    assert response.status_code == 200
    assert relation_ids(response, relation, key) == [first]


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_empties_relation(
    student_client, db_session, field, relation, key, make_rows
):
    first, _ = make_rows(db_session)
    edit_profile(student_client, **{field: [first]})

    response = edit_profile(student_client, **{field: []})

    assert response.status_code == 200
    assert relation_ids(response, relation, key) == []


@pytest.mark.parametrize(("field", "relation", "key", "make_rows"), RELATIONS)
def test_edit_rejects_unknown_relation_id(
    student_client, db_session, field, relation, key, make_rows
):
    first, _ = make_rows(db_session)

    response = edit_profile(student_client, **{field: [first, 999999]})

    assert response.status_code == 422
    assert "Unknown" in response.json()["detail"]


# ==========================================
# 6. PATCH /profile/edit : lieux
# ==========================================


def test_edit_sets_country_preference(student_client):
    response = edit_profile(student_client, location_preferences=[{"country_code": "FR"}])

    assert response.status_code == 200
    preferences = response.json()["student_profile"]["location_preferences"]
    assert [row["country_code"] for row in preferences] == ["FR"]


def test_edit_sets_precise_location_preference(student_client, location: Location):
    response = edit_profile(
        student_client,
        location_preferences=[
            {
                "country_code": "FR",
                "region_code": "11",
                "department_code": "75",
                "location_id": location.id,
            }
        ],
    )

    assert response.status_code == 200
    preference = response.json()["student_profile"]["location_preferences"][0]
    assert preference["region_code"] == "11"
    assert preference["department_code"] == "75"
    assert preference["location_id"] == location.id


def test_edit_replaces_location_preferences(student_client):
    edit_profile(student_client, location_preferences=[{"country_code": "FR"}])

    response = edit_profile(
        student_client, location_preferences=[{"country_code": "BE"}]
    )

    preferences = response.json()["student_profile"]["location_preferences"]
    assert [row["country_code"] for row in preferences] == ["BE"]


def test_edit_empties_location_preferences(student_client):
    edit_profile(student_client, location_preferences=[{"country_code": "FR"}])

    response = edit_profile(student_client, location_preferences=[])

    assert response.json()["student_profile"]["location_preferences"] == []


def test_edit_rejects_invalid_country(student_client):
    response = edit_profile(
        student_client, location_preferences=[{"country_code": "fr"}]
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "unknown_reference",
    [{"location_id": 999999}, {"region_code": "99"}, {"department_code": "99"}],
    ids=["location", "region", "department"],
)
def test_edit_rejects_unknown_location_reference(student_client, unknown_reference):
    response = edit_profile(
        student_client,
        location_preferences=[{"country_code": "FR", **unknown_reference}],
    )

    assert response.status_code == 422


# ==========================================
# 7. Recalcul de l'embedding (PATCH /profile/edit)
# ==========================================


def test_desired_roles_refresh_embedding(student_client, ml_model):
    response = edit_profile(student_client, desired_roles=["Backend"])

    assert response.status_code == 200
    assert ml_model.calls == ["Role: Backend."]


def test_skill_ids_refresh_embedding(student_client, ml_model, skill):
    response = edit_profile(student_client, skill_ids=[skill.id])

    assert response.status_code == 200
    assert ml_model.calls == ["Skills: Python."]


@pytest.mark.parametrize(
    "student_update",
    [{"bio": "Bonjour"}, {"first_name": "Ada"}, {"min_salary": 30000}],
    ids=["bio", "first_name", "min_salary"],
)
def test_other_fields_do_not_refresh_embedding(
    student_client, ml_model, student_update
):
    response = edit_profile(student_client, **student_update)

    assert response.status_code == 200
    assert ml_model.calls == []


def test_emptying_roles_clears_preferences_embedding(
    student_client, test_user, db_session
):
    edit_profile(student_client, desired_roles=["Backend"])
    profile = test_user.student_profile
    db_session.refresh(profile)
    assert profile.pref_embedding is not None

    response = edit_profile(student_client, desired_roles=[])

    assert response.status_code == 200
    db_session.refresh(profile)
    assert profile.pref_embedding is None
    assert profile.embedding is None


# ==========================================
# 8. Formations et expériences : lecture
# ==========================================


def test_list_is_empty_by_default(student_client, resource):
    response = student_client.get(resource.url)

    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_own_items_only(
    student_client, resource, test_user, other_student, db_session
):
    mine = make_item(db_session, resource, test_user, title="A moi")
    make_item(db_session, resource, other_student, title="A un autre")

    response = student_client.get(resource.url)

    assert [item["id"] for item in response.json()] == [mine.id]


# ==========================================
# 9. Formations et expériences : création
# ==========================================


def test_post_with_title_only(student_client, resource, test_user, db_session):
    response = student_client.post(resource.url, json={"title": "Titre"})

    assert response.status_code == 201
    item = db_session.get(resource.model, response.json()["id"])
    assert item.title == "Titre"
    assert item.student_id == test_user.student_profile.id


def test_post_with_all_fields(student_client, resource):
    payload = {
        "title": "Titre",
        "description": "Description",
        "start_date": "2024-01-01",
        "end_date": "2024-06-01",
        resource.optional_field: "Valeur",
    }

    response = student_client.post(resource.url, json=payload)

    assert response.status_code == 201
    assert response.json() | payload == response.json()


def test_post_refreshes_embedding(student_client, resource, ml_model):
    student_client.post(resource.url, json={"title": "Nouveau titre"})

    assert "Nouveau titre" in ml_model.calls[-1]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": "x" * 121},
        {"title": "Titre", "description": "x" * 1001},
        {"title": "Titre", "start_date": "2024-06-01", "end_date": "2024-01-01"},
        {"title": "Titre", "student_id": 1},
    ],
    ids=[
        "no_title",
        "empty_title",
        "too_long_title",
        "too_long_description",
        "start_after_end",
        "unknown_field",
    ],
)
def test_post_rejects_invalid_payload(
    student_client, resource, db_session, ml_model, payload
):
    response = student_client.post(resource.url, json=payload)

    assert response.status_code == 422
    assert db_session.scalars(select(resource.model)).all() == []
    assert ml_model.calls == []


# ==========================================
# 10. Formations et expériences : modification
# ==========================================


def test_patch_is_partial(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user, description="Conservee")

    response = student_client.patch(
        f"{resource.url}/{item.id}", json={"title": "Modifie"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Modifie"
    assert response.json()["description"] == "Conservee"


def test_patch_clears_optional_field(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user, description="A effacer")

    response = student_client.patch(
        f"{resource.url}/{item.id}", json={"description": None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None


def test_patch_empty_body_changes_nothing(
    student_client, resource, test_user, db_session
):
    item = make_item(db_session, resource, test_user)

    response = student_client.patch(f"{resource.url}/{item.id}", json={})

    assert response.status_code == 200
    assert response.json()["title"] == "Titre initial"


def test_patch_refreshes_embedding(
    student_client, resource, test_user, db_session, ml_model
):
    item = make_item(db_session, resource, test_user)

    student_client.patch(f"{resource.url}/{item.id}", json={"title": "Modifie"})

    assert "Modifie" in ml_model.calls[-1]


def test_patch_rejects_null_title(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user)

    response = student_client.patch(f"{resource.url}/{item.id}", json={"title": None})

    assert response.status_code == 400


def test_patch_rejects_unknown_field(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user)

    response = student_client.patch(f"{resource.url}/{item.id}", json={"student_id": 1})

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("stored", "update"),
    [
        ({"start_date": date(2024, 6, 1)}, {"end_date": "2024-01-01"}),
        ({"end_date": date(2024, 1, 1)}, {"start_date": "2024-06-01"}),
        ({}, {"start_date": "2024-06-01", "end_date": "2024-01-01"}),
    ],
    ids=["end_before_stored_start", "start_after_stored_end", "both_sent"],
)
def test_patch_rejects_inconsistent_dates(
    student_client, resource, test_user, db_session, stored, update
):
    item = make_item(db_session, resource, test_user, **stored)

    response = student_client.patch(f"{resource.url}/{item.id}", json=update)

    assert response.status_code == 422


def test_patch_accepts_consistent_dates(
    student_client, resource, test_user, db_session
):
    item = make_item(db_session, resource, test_user, start_date=date(2024, 1, 1))

    response = student_client.patch(
        f"{resource.url}/{item.id}", json={"end_date": "2024-06-01"}
    )

    assert response.status_code == 200
    assert response.json()["start_date"] == "2024-01-01"
    assert response.json()["end_date"] == "2024-06-01"


def test_patch_clears_end_date(student_client, resource, test_user, db_session):
    item = make_item(
        db_session,
        resource,
        test_user,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 1),
    )

    response = student_client.patch(f"{resource.url}/{item.id}", json={"end_date": None})

    assert response.status_code == 200
    assert response.json()["end_date"] is None


def test_patch_unknown_id(student_client, resource):
    response = student_client.patch(f"{resource.url}/999999", json={"title": "x"})

    assert response.status_code == 404


def test_patch_item_of_other_student(
    student_client, resource, test_user, other_student, db_session
):
    item = make_item(db_session, resource, other_student)

    response = student_client.patch(
        f"{resource.url}/{item.id}", json={"title": "Pirate"}
    )

    assert response.status_code == 404
    db_session.refresh(item)
    assert item.title == "Titre initial"


# ==========================================
# 11. Formations et expériences : suppression
# ==========================================


def test_delete_removes_item(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user)
    item_id = item.id

    response = student_client.delete(f"{resource.url}/{item_id}")

    assert response.status_code == 204
    assert db_session.get(resource.model, item_id) is None
    assert student_client.get(resource.url).json() == []


def test_delete_twice(student_client, resource, test_user, db_session):
    item = make_item(db_session, resource, test_user)
    url = f"{resource.url}/{item.id}"
    student_client.delete(url)

    assert student_client.delete(url).status_code == 404


def test_delete_unknown_id(student_client, resource):
    assert student_client.delete(f"{resource.url}/999999").status_code == 404


def test_delete_item_of_other_student(
    student_client, resource, test_user, other_student, db_session
):
    item = make_item(db_session, resource, other_student)

    response = student_client.delete(f"{resource.url}/{item.id}")

    assert response.status_code == 404
    db_session.refresh(item)
    assert item.title == "Titre initial"


def test_delete_refreshes_embedding_without_the_item(
    student_client, resource, test_user, db_session, ml_model
):
    edit_profile(student_client, desired_roles=["Backend"])
    item = make_item(db_session, resource, test_user, title="Titre supprime")
    ml_model.calls.clear()

    student_client.delete(f"{resource.url}/{item.id}")

    assert ml_model.calls == ["Role: Backend."]


def test_delete_last_item_clears_preferences_embedding(
    student_client, resource, test_user, db_session
):
    item_id = student_client.post(resource.url, json={"title": "Seul titre"}).json()["id"]
    profile = test_user.student_profile
    db_session.refresh(profile)
    assert profile.pref_embedding is not None

    student_client.delete(f"{resource.url}/{item_id}")

    db_session.refresh(profile)
    assert profile.pref_embedding is None
