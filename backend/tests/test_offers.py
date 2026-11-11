"""
Tests des routes /api/offers.

GET /api/offers/ n'est pas testée : la route ne contient pas encore de code.
"""

from datetime import UTC, datetime, timedelta

import numpy as np
import pytest
from sqlalchemy import select

from app.models import JobOffer, StudentOfferInteraction

OFFERS_URL = "/api/offers"
LISTS = [
    pytest.param("saved", "saved_at", id="saved"),
    pytest.param("applied", "applied_at", id="applied"),
]


def now() -> datetime:
    return datetime.now(UTC)


def interact(db_session, user, offer, **states) -> None:
    db_session.add(
        StudentOfferInteraction(
            student_id=user.student_profile.id, job_offer_id=offer.id, **states
        )
    )
    db_session.commit()


def vector(*head: float) -> np.ndarray:
    values = np.zeros(384, dtype=np.float32)
    values[: len(head)] = head
    return values


def ids(response) -> list[int]:
    assert response.status_code == 200, response.text
    return [offer["id"] for offer in response.json()]


# ==========================================
# 1. Acces
# ==========================================

READ_ROUTES = [
    f"{OFFERS_URL}/saved",
    f"{OFFERS_URL}/applied",
    f"{OFFERS_URL}/1",
    f"{OFFERS_URL}/1/similar-offers",
]


@pytest.mark.parametrize("url", READ_ROUTES)
def test_read_routes_reject_missing_cookie(client, url):
    assert client.get(url).status_code == 401


@pytest.mark.parametrize("url", READ_ROUTES)
def test_read_routes_reject_invalid_token(client, url):
    client.cookies.set("access_token", "jeton-invalide")
    assert client.get(url).status_code == 401


@pytest.mark.parametrize("url", READ_ROUTES)
def test_read_routes_reject_staff(staff_client, url):
    assert staff_client.get(url).status_code == 403


# ==========================================
# 2. GET /offers/saved et /offers/applied
# ==========================================


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_is_empty_by_default(student_client, path, state):
    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == []


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_returns_the_offers_of_the_student(
    staff_user, student_client, test_user, make_offer, db_session, path, state
):
    # staff_user décale les ids : user.id et student_profile.id sont différents
    assert test_user.id != test_user.student_profile.id
    offer = make_offer()
    interact(db_session, test_user, offer, **{state: now()})

    response = student_client.get(f"{OFFERS_URL}/{path}")

    assert ids(response) == [offer.id]
    assert response.json()[0]["company"]["name"] == "Test Company"


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_orders_most_recent_first(
    student_client, test_user, make_offer, db_session, path, state
):
    older = make_offer()
    newer = make_offer()
    interact(db_session, test_user, older, **{state: now() - timedelta(days=2)})
    interact(db_session, test_user, newer, **{state: now() - timedelta(days=1)})

    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == [newer.id, older.id]


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_excludes_masked_offers(
    student_client, test_user, make_offer, db_session, path, state
):
    interact(
        db_session, test_user, make_offer(), **{state: now(), "masked_at": now()}
    )

    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == []


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_excludes_unconfirmed_offers(
    student_client, test_user, make_offer, db_session, path, state
):
    interact(db_session, test_user, make_offer(is_confirmed=False), **{state: now()})

    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == []


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_excludes_other_interactions(
    student_client, test_user, make_offer, db_session, path, state
):
    interact(db_session, test_user, make_offer(), clicked_at=now())

    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == []


@pytest.mark.parametrize(("path", "state"), LISTS)
def test_list_excludes_offers_of_other_students(
    student_client, other_student, make_offer, db_session, path, state
):
    interact(db_session, other_student, make_offer(), **{state: now()})

    assert ids(student_client.get(f"{OFFERS_URL}/{path}")) == []


def test_offer_in_both_lists(student_client, test_user, make_offer, db_session):
    offer = make_offer()
    interact(db_session, test_user, offer, saved_at=now(), applied_at=now())

    assert ids(student_client.get(f"{OFFERS_URL}/saved")) == [offer.id]
    assert ids(student_client.get(f"{OFFERS_URL}/applied")) == [offer.id]


def test_unsaved_offer_leaves_the_saved_list(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    payload = {"job_offer_id": offer.id}
    date_sent = (now() - timedelta(days=1)).isoformat()
    student_client.patch("/api/interaction/", json={**payload, "saved_at": date_sent})

    student_client.patch("/api/interaction/", json={**payload, "saved_at": None})

    assert ids(student_client.get(f"{OFFERS_URL}/saved")) == []


# ==========================================
# 3. GET /offers/{id}
# ==========================================


def test_get_offer(student_client, make_offer, company):
    offer = make_offer(title="Data", salary_min=30000, salary_max=40000)

    response = student_client.get(f"{OFFERS_URL}/{offer.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == offer.id
    assert data["title"] == "Data"
    assert data["salary_min"] == 30000
    assert data["company"] == {
        "id": company.id,
        "name": company.name,
        "url_website": company.url_website,
        "url_logo": company.url_logo,
    }


def test_get_offer_does_not_expose_the_embedding(student_client, make_offer):
    offer = make_offer(embedding=vector(1))

    response = student_client.get(f"{OFFERS_URL}/{offer.id}")

    assert "embedding" not in response.json()


def test_get_offer_without_location(student_client, make_offer):
    offer = make_offer(location_id=None)

    response = student_client.get(f"{OFFERS_URL}/{offer.id}")

    assert response.status_code == 200


def test_get_unknown_offer(student_client):
    assert student_client.get(f"{OFFERS_URL}/999999").status_code == 404


def test_get_offer_with_invalid_id(student_client):
    assert student_client.get(f"{OFFERS_URL}/abc").status_code == 422


# ==========================================
# 4. GET /offers/{id}/similar-offers
# ==========================================


def similar(client, offer) -> list[int]:
    return ids(client.get(f"{OFFERS_URL}/{offer.id}/similar-offers"))


def test_similar_unknown_offer(student_client):
    response = student_client.get(f"{OFFERS_URL}/999999/similar-offers")

    assert response.status_code == 404


def test_similar_is_empty_without_source_embedding(student_client, make_offer):
    make_offer(embedding=vector(1, 0))

    assert similar(student_client, make_offer(embedding=None)) == []


def test_similar_is_empty_without_other_offer(student_client, make_offer):
    assert similar(student_client, make_offer(embedding=vector(1, 0))) == []


def test_similar_orders_by_similarity(student_client, make_offer):
    source = make_offer(embedding=vector(1, 0))
    far = make_offer(embedding=vector(0, 1))
    close = make_offer(embedding=vector(1, 0.1))
    middle = make_offer(embedding=vector(1, 1))

    assert similar(student_client, source) == [close.id, middle.id, far.id]


def test_similar_returns_five_offers_at_most(student_client, make_offer):
    source = make_offer(embedding=vector(1, 0))
    offers = [make_offer(embedding=vector(1, i / 10)) for i in range(7)]

    assert similar(student_client, source) == [offer.id for offer in offers[:5]]


@pytest.mark.parametrize(
    "excluded",
    [
        {"embedding": None},
        {"active": False, "closed_at": now()},
        {"published_at": now() - timedelta(days=31)},
        {"published_at": now() + timedelta(days=1)},
        {"is_confirmed": False},
    ],
    ids=["no_embedding", "closed", "too_old", "not_published_yet", "unconfirmed"],
)
def test_similar_excludes_offer(student_client, make_offer, excluded):
    source = make_offer(embedding=vector(1, 0))
    valid = make_offer(embedding=vector(1, 0))
    make_offer(**{"embedding": vector(1, 0), **excluded})

    assert similar(student_client, source) == [valid.id]


@pytest.mark.parametrize("state", ["masked_at", "applied_at"])
def test_similar_excludes_offers_of_the_student(
    student_client, test_user, make_offer, db_session, state
):
    source = make_offer(embedding=vector(1, 0))
    valid = make_offer(embedding=vector(1, 0))
    interact(
        db_session,
        test_user,
        make_offer(embedding=vector(1, 0)),
        **{state: now()},
    )

    assert similar(student_client, source) == [valid.id]


def test_similar_ignores_interactions_of_other_students(
    student_client, other_student, make_offer, db_session
):
    source = make_offer(embedding=vector(1, 0))
    offer = make_offer(embedding=vector(1, 0))
    interact(db_session, other_student, offer, masked_at=now())

    assert similar(student_client, source) == [offer.id]


# ==========================================
# 5. POST /offers/
# ==========================================


@pytest.fixture
def offer_payload(company, location):
    def _offer_payload(**overrides) -> dict:
        return {
            "company": {"id": company.id, "name": company.name},
            "location": {"id": location.id},
            "title": "Developpeur",
            "description": "Une API.",
            "application_url": "https://example.com/apply",
            "start_date": (now() + timedelta(days=30)).isoformat(),
            **overrides,
        }

    return _offer_payload


def test_post_offer_requires_authentication(client, offer_payload, db_session):
    response = client.post(f"{OFFERS_URL}/", json=offer_payload())

    assert response.status_code == 401
    assert db_session.scalars(select(JobOffer)).all() == []


def test_post_offer(student_client, offer_payload, company, db_session):
    response = student_client.post(f"{OFFERS_URL}/", json=offer_payload())

    assert response.status_code == 201
    assert response.json()["title"] == "Developpeur"
    offer = db_session.get(JobOffer, response.json()["id"])
    assert offer.company_id == company.id
    assert offer.application_url == "https://example.com/apply"


def test_post_offer_stores_the_author(
    student_client, offer_payload, test_user, db_session
):
    response = student_client.post(f"{OFFERS_URL}/", json=offer_payload())

    offer = db_session.get(JobOffer, response.json()["id"])
    assert offer.submitted_by_user_id == test_user.id


def test_post_offer_is_not_confirmed(student_client, offer_payload, db_session):
    response = student_client.post(f"{OFFERS_URL}/", json=offer_payload())

    assert db_session.get(JobOffer, response.json()["id"]).is_confirmed is False


def test_post_offer_as_staff(staff_client, offer_payload):
    response = staff_client.post(f"{OFFERS_URL}/", json=offer_payload())

    assert response.status_code == 201


def test_post_offer_computes_the_embedding(
    student_client, offer_payload, ml_model, db_session
):
    response = student_client.post(f"{OFFERS_URL}/", json=offer_payload())

    assert ml_model.calls == ["Role: Developpeur. Description: Une API."]
    assert db_session.get(JobOffer, response.json()["id"]).embedding is not None


def test_post_offer_with_skills(
    student_client, offer_payload, skill, ml_model, db_session
):
<<<<<<< HEAD
    response = student_client.post(
        f"{OFFERS_URL}/", json=offer_payload(skill_ids=[skill.id, skill.id])
=======
    skill_ref = {"skill": {"id": skill.id}}
    response = student_client.post(
        f"{OFFERS_URL}/", json=offer_payload(skills=[skill_ref, skill_ref])
>>>>>>> origin/main
    )

    assert response.status_code == 201
    offer = db_session.get(JobOffer, response.json()["id"])
    assert [job_skill.skill_id for job_skill in offer.skills] == [skill.id]
    assert "Skills: Python." in ml_model.calls[0]


<<<<<<< HEAD
def test_post_offer_rejects_unknown_skill(student_client, offer_payload, db_session):
    response = student_client.post(
        f"{OFFERS_URL}/", json=offer_payload(skill_ids=[999999])
=======
def test_post_offer_stores_is_necessary(
    student_client, offer_payload, skill, db_session
):
    response = student_client.post(
        f"{OFFERS_URL}/",
        json=offer_payload(skills=[{"skill": {"id": skill.id}, "is_necessary": True}]),
    )

    assert response.status_code == 201
    assert response.json()["skills"][0]["is_necessary"] is True
    offer = db_session.get(JobOffer, response.json()["id"])
    assert offer.skills[0].is_necessary is True


def test_post_offer_ignores_reference_fields(
    student_client, offer_payload, company, db_session
):
    original_name = company.name
    response = student_client.post(
        f"{OFFERS_URL}/",
        json=offer_payload(company={"id": company.id, "name": "Autre"}),
    )

    assert response.status_code == 201
    assert response.json()["company"]["name"] == original_name
    db_session.refresh(company)
    assert company.name == original_name


def test_post_offer_rejects_unknown_skill(student_client, offer_payload, db_session):
    response = student_client.post(
        f"{OFFERS_URL}/", json=offer_payload(skills=[{"skill": {"id": 999999}}])
>>>>>>> origin/main
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Unknown skill id"


def test_post_offer_rejects_unknown_company(student_client, offer_payload):
    response = student_client.post(
<<<<<<< HEAD
        f"{OFFERS_URL}/", json=offer_payload(company_id=999999)
    )

    assert response.status_code == 422


def test_post_offer_rejects_closed_active_offer(student_client, offer_payload):
=======
        f"{OFFERS_URL}/", json=offer_payload(company={"id": 999999})
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Unknown company id"


def test_post_offer_rejects_unknown_location(student_client, offer_payload):
    response = student_client.post(
        f"{OFFERS_URL}/", json=offer_payload(location={"id": 999999})
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Unknown location id"


def test_post_offer_rejects_server_fields(student_client, offer_payload):
>>>>>>> origin/main
    response = student_client.post(
        f"{OFFERS_URL}/",
        json=offer_payload(closed_at=now().isoformat(), active=True),
    )

    assert response.status_code == 422


def test_post_offer_rejects_invalid_schema(student_client, offer_payload):
    response = student_client.post(f"{OFFERS_URL}/", json=offer_payload(title=""))

    assert response.status_code == 422
