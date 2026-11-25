"""
Tests de PATCH /api/interaction/.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from threading import Barrier

import numpy as np
import pytest
from app.models import (
    Company,
    JobOffer,
    StudentBadge,
    StudentGamification,
    StudentOfferInteraction,
    StudentProfile,
    User,
)
from app.reco import hooks
from app.services.game import (
    BADGE_FIRST_APPLY,
    BADGE_FIRST_SAVE,
    XP_APPLY,
    XP_SAVE_OFFER,
)
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

URL = "/api/interaction/"

REVERSIBLE_STATES = ["saved_at", "masked_at"]
OTHER_STATES = ["clicked_at", "viewed_10s_at", "site_visited_at", "applied_at"]


def days_ago(days: int) -> datetime:
    return datetime.now(UTC) - timedelta(days=days)


def as_json(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def send(client, offer, **states):
    payload = {key: as_json(value) for key, value in states.items()}
    return client.patch(URL, json={"job_offer_id": offer.id, **payload})


def stored(db_session, user, offer) -> StudentOfferInteraction | None:
    db_session.expire_all()
    return db_session.get(
        StudentOfferInteraction,
        {"student_id": user.student_profile.id, "job_offer_id": offer.id},
    )


def vector(*head: float) -> np.ndarray:
    values = np.zeros(384, dtype=np.float32)
    values[: len(head)] = head
    return values


def normalized(values: np.ndarray) -> np.ndarray:
    return values / np.linalg.norm(values)


# ==========================================
# 1. Acces et validation
# ==========================================


def test_rejects_missing_cookie(client):
    response = client.patch(URL, json={"job_offer_id": 1})

    assert response.status_code == 401


def test_rejects_staff(staff_client, make_offer, db_session):
    offer = make_offer()

    response = send(staff_client, offer, saved_at=days_ago(1))

    assert response.status_code == 403
    assert db_session.scalars(select(StudentOfferInteraction)).all() == []


def test_rejects_unknown_offer(student_client, db_session):
    response = student_client.patch(URL, json={"job_offer_id": 999999})

    assert response.status_code == 404
    assert db_session.scalars(select(StudentOfferInteraction)).all() == []


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"job_offer_id": "abc"},
        {"job_offer_id": 1, "saved_at": "pas-une-date"},
        {"job_offer_id": 1, "saved_at": "2026-01-01T10:00:00"},
        {"job_offer_id": 1, "saved_at": "2999-01-01T10:00:00Z"},
    ],
    ids=["no_offer", "invalid_offer", "invalid_date", "no_timezone", "future_date"],
)
def test_rejects_invalid_payload(student_client, payload):
    assert student_client.patch(URL, json=payload).status_code == 422


# ==========================================
# 2. Creation et mise a jour
# ==========================================


def test_first_patch_creates_the_interaction(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    clicked_at = days_ago(1)

    response = send(student_client, offer, clicked_at=clicked_at)

    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == test_user.student_profile.id
    assert data["job_offer_id"] == offer.id
    assert data["score"] == 1
    assert stored(db_session, test_user, offer).clicked_at == clicked_at


def test_second_patch_updates_the_same_row(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    send(student_client, offer, clicked_at=days_ago(2))

    response = send(student_client, offer, saved_at=days_ago(1))

    assert response.status_code == 200
    assert response.json()["score"] == 5
    assert len(db_session.scalars(select(StudentOfferInteraction)).all()) == 1


def test_absent_fields_are_left_unchanged(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    clicked_at = days_ago(2)
    send(student_client, offer, clicked_at=clicked_at)

    send(student_client, offer, saved_at=days_ago(1))

    assert stored(db_session, test_user, offer).clicked_at == clicked_at


def test_payload_without_state_creates_an_empty_interaction(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()

    response = send(student_client, offer)

    assert response.status_code == 200
    assert response.json()["score"] == 0
    assert stored(db_session, test_user, offer) is not None


def test_students_have_separate_interactions(
    client,
    auth_cookies,
    other_student_cookies,
    test_user,
    other_student,
    make_offer,
    db_session,
):
    offer = make_offer()

    client.cookies.set("access_token", auth_cookies["access_token"])
    send(client, offer, saved_at=days_ago(1))
    client.cookies.set("access_token", other_student_cookies["access_token"])
    send(client, offer, clicked_at=days_ago(1))

    assert stored(db_session, test_user, offer).score == 4
    assert stored(db_session, other_student, offer).score == 1


def test_one_student_can_interact_with_several_offers(
    student_client, make_offer, db_session
):
    send(student_client, make_offer(), saved_at=days_ago(1))
    send(student_client, make_offer(), clicked_at=days_ago(1))

    assert len(db_session.scalars(select(StudentOfferInteraction)).all()) == 2


# ==========================================
# 3. Etats reversibles : saved_at et masked_at
# ==========================================


@pytest.mark.parametrize("state", REVERSIBLE_STATES)
def test_reversible_date_sets_empty_state(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    date_sent = days_ago(1)

    response = send(student_client, offer, **{state: date_sent})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) == date_sent


@pytest.mark.parametrize("state", REVERSIBLE_STATES)
def test_reversible_date_keeps_the_first_date(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    first_date = days_ago(2)
    send(student_client, offer, **{state: first_date})

    response = send(student_client, offer, **{state: days_ago(1)})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) == first_date


@pytest.mark.parametrize("state", REVERSIBLE_STATES)
def test_reversible_none_clears_the_state(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    send(student_client, offer, **{state: days_ago(1)})

    response = send(student_client, offer, **{state: None})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) is None


@pytest.mark.parametrize("state", REVERSIBLE_STATES)
def test_reversible_none_on_empty_state_changes_nothing(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()

    response = send(student_client, offer, **{state: None})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) is None


@pytest.mark.parametrize("state", REVERSIBLE_STATES)
def test_same_signal_sent_twice_gives_the_same_result(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    date_sent = days_ago(1)

    send(student_client, offer, **{state: date_sent})
    send(student_client, offer, **{state: date_sent})

    assert getattr(stored(db_session, test_user, offer), state) == date_sent


# ==========================================
# 4. Etats non reversibles
# ==========================================


@pytest.mark.parametrize("state", OTHER_STATES)
def test_date_sets_empty_state(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    date_sent = days_ago(1)

    response = send(student_client, offer, **{state: date_sent})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) == date_sent


@pytest.mark.parametrize("state", OTHER_STATES)
def test_new_date_replaces_the_date(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    send(student_client, offer, **{state: days_ago(2)})
    new_date = days_ago(1)

    response = send(student_client, offer, **{state: new_date})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) == new_date


@pytest.mark.parametrize("state", OTHER_STATES)
def test_none_on_reached_state_is_a_conflict(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()
    date_sent = days_ago(1)
    send(student_client, offer, **{state: date_sent})

    response = send(student_client, offer, **{state: None})

    assert response.status_code == 409
    assert state in response.json()["detail"]
    db_session.rollback()
    assert getattr(stored(db_session, test_user, offer), state) == date_sent


@pytest.mark.parametrize("state", OTHER_STATES)
def test_none_on_empty_state_changes_nothing(
    student_client, test_user, make_offer, db_session, state
):
    offer = make_offer()

    response = send(student_client, offer, **{state: None})

    assert response.status_code == 200
    assert getattr(stored(db_session, test_user, offer), state) is None


def test_conflict_saves_nothing_from_the_payload(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    send(student_client, offer, applied_at=days_ago(2))

    # saved_at est traité avant applied_at dans la boucle du hook
    response = send(student_client, offer, saved_at=days_ago(1), applied_at=None)

    assert response.status_code == 409
    # get_db ferme la session en production, ce qui annule la modification
    db_session.rollback()
    assert stored(db_session, test_user, offer).saved_at is None


# ==========================================
# 5. Score
# ==========================================


@pytest.mark.parametrize(
    ("state", "weight"),
    [
        ("clicked_at", 1),
        ("viewed_10s_at", 2),
        ("saved_at", 4),
        ("site_visited_at", 6),
        ("applied_at", 8),
    ],
)
def test_score_uses_the_weight_of_the_state(student_client, make_offer, state, weight):
    response = send(student_client, make_offer(), **{state: days_ago(1)})

    assert response.json()["score"] == weight


def test_score_sums_all_states(student_client, make_offer):
    response = send(
        student_client,
        make_offer(),
        clicked_at=days_ago(1),
        viewed_10s_at=days_ago(1),
        saved_at=days_ago(1),
        site_visited_at=days_ago(1),
        applied_at=days_ago(1),
    )

    assert response.json()["score"] == 21


def test_score_loses_the_saved_weight(student_client, make_offer):
    offer = make_offer()
    send(student_client, offer, clicked_at=days_ago(1), saved_at=days_ago(1))

    response = send(student_client, offer, saved_at=None)

    assert response.json()["score"] == 1


def test_mask_does_not_change_the_score(student_client, make_offer):
    offer = make_offer()
    send(student_client, offer, saved_at=days_ago(1))

    response = send(student_client, offer, masked_at=days_ago(1))

    assert response.json()["score"] == 4


def test_new_date_does_not_change_the_score(student_client, make_offer):
    offer = make_offer()
    send(student_client, offer, clicked_at=days_ago(2))

    response = send(student_client, offer, clicked_at=days_ago(1))

    assert response.json()["score"] == 1


# ==========================================
# 6. Embeddings
# ==========================================


@pytest.fixture
def embedding_updates(monkeypatch):
    """Compte les recalculs, sans changer le comportement."""
    calls = []
    original = hooks.update_interaction_embedding

    def spy(session, student):
        calls.append(student.id)
        original(session, student)

    monkeypatch.setattr(hooks, "update_interaction_embedding", spy)
    return calls


def profile_of(db_session, user) -> StudentProfile:
    db_session.expire_all()
    return user.student_profile


def test_interaction_builds_the_embedding(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer(embedding=vector(3, 4))

    send(student_client, offer, saved_at=days_ago(1))

    profile = profile_of(db_session, test_user)
    assert profile.nb_interactions == 1
    assert np.allclose(profile.inter_embedding, normalized(vector(3, 4)), atol=1e-5)
    assert np.allclose(profile.embedding, normalized(vector(3, 4)), atol=1e-5)


def test_embedding_is_weighted_by_the_scores(
    student_client, test_user, make_offer, db_session
):
    first = make_offer(embedding=vector(1, 0))
    second = make_offer(embedding=vector(0, 1))

    send(student_client, first, saved_at=days_ago(1))
    send(student_client, second, applied_at=days_ago(1))

    profile = profile_of(db_session, test_user)
    assert profile.nb_interactions == 2
    assert np.allclose(profile.inter_embedding, normalized(vector(4, 8)), atol=1e-5)


def test_embedding_blends_with_preferences(
    student_client, test_user, make_offer, db_session
):
    profile = test_user.student_profile
    profile.pref_embedding = vector(1, 0)
    db_session.commit()
    offer = make_offer(embedding=vector(0, 1))

    send(student_client, offer, saved_at=days_ago(1))

    # une interaction : a = 0.5 + 0.5 / 2 = 0.75
    profile = profile_of(db_session, test_user)
    assert np.allclose(profile.embedding, normalized(vector(0.75, 0.25)), atol=1e-5)


def test_masked_offer_leaves_the_embedding(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer(embedding=vector(1, 0))
    send(student_client, offer, saved_at=days_ago(1))

    send(student_client, offer, masked_at=days_ago(1))

    profile = profile_of(db_session, test_user)
    assert profile.nb_interactions == 0
    assert profile.inter_embedding is None
    assert profile.embedding is None


def test_unmasked_offer_comes_back_in_the_embedding(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer(embedding=vector(1, 0))
    send(student_client, offer, saved_at=days_ago(1), masked_at=days_ago(1))

    send(student_client, offer, masked_at=None)

    assert profile_of(db_session, test_user).nb_interactions == 1


def test_unsaved_offer_with_zero_score_leaves_the_embedding(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer(embedding=vector(1, 0))
    send(student_client, offer, saved_at=days_ago(1))

    send(student_client, offer, saved_at=None)

    profile = profile_of(db_session, test_user)
    assert profile.nb_interactions == 0
    assert profile.inter_embedding is None


def test_offer_without_embedding_is_ignored(
    student_client, test_user, make_offer, db_session
):
    send(student_client, make_offer(embedding=None), saved_at=days_ago(1))

    assert profile_of(db_session, test_user).nb_interactions == 0


def test_other_student_embedding_is_untouched(
    student_client, other_student, make_offer, db_session
):
    send(student_client, make_offer(embedding=vector(1, 0)), saved_at=days_ago(1))

    assert profile_of(db_session, other_student).nb_interactions == 0


def test_score_change_recomputes_embedding(
    student_client, make_offer, embedding_updates
):
    send(student_client, make_offer(), saved_at=days_ago(1))

    assert len(embedding_updates) == 1


def test_mask_recomputes_embedding(student_client, make_offer, embedding_updates):
    send(student_client, make_offer(), masked_at=days_ago(1))

    assert len(embedding_updates) == 1


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ({"saved_at": 2}, {"saved_at": 1}),
        ({"clicked_at": 2}, {"clicked_at": 1}),
        ({}, {"saved_at": None}),
    ],
    ids=["same_saved_state", "new_click_date", "clear_empty_state"],
)
def test_no_change_does_not_recompute_embedding(
    student_client, make_offer, embedding_updates, first, second
):
    offer = make_offer()
    send(student_client, offer, **{k: days_ago(v) for k, v in first.items()})
    embedding_updates.clear()

    send(
        student_client,
        offer,
        **{k: days_ago(v) if v else None for k, v in second.items()},
    )

    assert embedding_updates == []


# ==========================================
# 7. Concurrence
# ==========================================


@pytest.fixture
def committed_pair(db_engine):
    """Crée un étudiant et une offre réellement enregistrés, puis les supprime."""
    with Session(db_engine) as session:
        company = Company(name="Concurrence")
        user = User(
            login="concurrent",
            email="concurrent@example.com",
            role="student",
            student_profile=StudentProfile(
                first_name="Con",
                last_name="Current",
                cursus=True,
                level=1,
                campus="Paris",
            ),
        )
        offer = JobOffer(
            company=company,
            title="Offre",
            description="Description",
            application_url="https://example.com",
            start_date=date.today(),
            published_at=days_ago(1),
        )
        session.add_all([user, offer])
        session.commit()
        ids = (user.student_profile.id, offer.id, user.id, company.id)

    yield ids[:2]

    with Session(db_engine) as session:
        session.execute(delete(JobOffer).where(JobOffer.id == ids[1]))
        session.execute(delete(StudentProfile).where(StudentProfile.id == ids[0]))
        session.execute(delete(User).where(User.id == ids[2]))
        session.execute(delete(Company).where(Company.id == ids[3]))
        session.commit()


def test_simultaneous_first_interactions_create_one_row(db_engine, committed_pair):
    student_id, offer_id = committed_pair
    barrier = Barrier(2, timeout=5)

    def apply(state: str) -> None:
        with Session(db_engine) as session:
            student = session.get(StudentProfile, student_id)
            offer = session.get(JobOffer, offer_id)
            assert student is not None
            assert offer is not None
            barrier.wait()
            hooks.on_new_interaction(session, student, offer, {state: days_ago(1)})
            session.commit()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(apply, state) for state in ("clicked_at", "saved_at")]
        for future in futures:
            future.result(timeout=10)

    with Session(db_engine) as session:
        rows = session.scalars(
            select(StudentOfferInteraction).where(
                StudentOfferInteraction.student_id == student_id
            )
        ).all()
        assert len(rows) == 1
        assert rows[0].score == 5


# ==========================================
# 6. Gamification: Badges et XP
# ==========================================


def test_first_apply_awards_xp_and_badge(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    student_id = test_user.student_profile.id

    response = send(student_client, offer, applied_at=days_ago(1))
    assert response.status_code == 200

    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_APPLY

    badge = db_session.scalars(
        select(StudentBadge).where(
            StudentBadge.student_id == student_id,
            StudentBadge.badge_code == BADGE_FIRST_APPLY,
        )
    ).first()
    assert badge is not None

    # Un patch ultérieur sur cette offre appliquée ne doit pas rajouter d'XP ni dupliquer le badge
    send(student_client, offer, clicked_at=days_ago(1))
    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_APPLY

    badges = db_session.scalars(
        select(StudentBadge).where(
            StudentBadge.student_id == student_id,
            StudentBadge.badge_code == BADGE_FIRST_APPLY,
        )
    ).all()
    assert len(badges) == 1


def test_first_save_awards_xp_and_badge(
    student_client, test_user, make_offer, db_session
):
    offer = make_offer()
    student_id = test_user.student_profile.id

    response = send(student_client, offer, saved_at=days_ago(1))
    assert response.status_code == 200

    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_SAVE_OFFER

    badge = db_session.scalars(
        select(StudentBadge).where(
            StudentBadge.student_id == student_id,
            StudentBadge.badge_code == BADGE_FIRST_SAVE,
        )
    ).first()
    assert badge is not None

    # Un second patch sur la même offre ne réattribue pas d'XP
    send(student_client, offer, clicked_at=days_ago(1))
    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_SAVE_OFFER


def test_saving_second_offer_awards_xp_without_duplicating_badge(
    student_client, test_user, make_offer, db_session
):
    offer1 = make_offer()
    offer2 = make_offer()
    student_id = test_user.student_profile.id

    send(student_client, offer1, saved_at=days_ago(2))
    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_SAVE_OFFER

    send(student_client, offer2, saved_at=days_ago(1))
    db_session.expire_all()
    gamif = db_session.get(StudentGamification, student_id)
    assert gamif is not None
    assert gamif.xp == XP_SAVE_OFFER * 2

    badges = db_session.scalars(
        select(StudentBadge).where(
            StudentBadge.student_id == student_id,
            StudentBadge.badge_code == BADGE_FIRST_SAVE,
        )
    ).all()
    assert len(badges) == 1
