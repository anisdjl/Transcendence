"""
Tests unitaires des fonctions de calcul de app.reco.hooks.

Les objets ne sont pas enregistrés en base : ces fonctions ne font que lire et
écrire leurs attributs. La partie SQL est testée à travers les routes
(test_interaction.py, test_offers.py).
"""

from datetime import UTC, datetime
from types import SimpleNamespace

import numpy as np
import pytest
from app.models import (
    Education,
    JobOffer,
    JobSkill,
    Skill,
    StudentOfferInteraction,
    StudentProfile,
    StudentSkill,
    User,
    WorkExperience,
)
from app.reco import hooks


def unit(*values: float) -> np.ndarray:
    vector = np.array(values, dtype=np.float32)
    return vector / np.linalg.norm(vector)


def fake_request(model) -> SimpleNamespace:
    return SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(ml_model=model)))


def make_user(**profile_fields) -> User:
    """
    Reproduit un profil lu en base : desired_roles est une liste vide par
    défaut, jamais None.
    """
    profile_fields.setdefault("desired_roles", [])
    return User(student_profile=StudentProfile(**profile_fields))


# ==========================================
# 1. _normalize
# ==========================================


def test_normalize_returns_unit_vector():
    assert np.allclose(hooks._normalize([3.0, 4.0]), [0.6, 0.8])


def test_normalize_keeps_unit_vector():
    assert np.allclose(hooks._normalize(unit(1, 0)), [1, 0])


def test_normalize_returns_float32_array():
    assert hooks._normalize([1, 1]).dtype == np.float32


def test_normalize_returns_none_for_zero_vector():
    assert hooks._normalize([0.0, 0.0]) is None


# ==========================================
# 2. compute_interaction_score
# ==========================================

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_score_is_zero_without_state():
    assert hooks.compute_interaction_score(StudentOfferInteraction()) == 0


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
def test_score_uses_the_weight_of_each_state(state, weight):
    interaction = StudentOfferInteraction(**{state: NOW})
    assert hooks.compute_interaction_score(interaction) == weight


def test_score_sums_the_states():
    interaction = StudentOfferInteraction(clicked_at=NOW, saved_at=NOW, applied_at=NOW)
    assert hooks.compute_interaction_score(interaction) == 13


def test_score_with_all_states():
    interaction = StudentOfferInteraction(
        **{state: NOW for state in hooks.INTERACTION_WEIGHTS}
    )
    assert hooks.compute_interaction_score(interaction) == 21


def test_masked_state_has_no_weight():
    interaction = StudentOfferInteraction(masked_at=NOW)
    assert hooks.compute_interaction_score(interaction) == 0


def test_masked_state_does_not_change_the_score():
    interaction = StudentOfferInteraction(saved_at=NOW, masked_at=NOW)
    assert hooks.compute_interaction_score(interaction) == 4


# ==========================================
# 3. update_student_embedding
# ==========================================


def test_student_embedding_is_none_without_embeddings():
    student = StudentProfile(embedding=unit(1, 0))
    hooks.update_student_embedding(student)
    assert student.embedding is None


def test_student_embedding_uses_preferences_alone():
    student = StudentProfile(pref_embedding=unit(1, 0), nb_interactions=3)
    hooks.update_student_embedding(student)
    assert np.allclose(student.embedding, unit(1, 0))


def test_student_embedding_uses_interactions_alone():
    student = StudentProfile(inter_embedding=unit(0, 1), nb_interactions=3)
    hooks.update_student_embedding(student)
    assert np.allclose(student.embedding, unit(0, 1))


def test_student_embedding_ignores_zero_preferences():
    student = StudentProfile(
        pref_embedding=[0.0, 0.0], inter_embedding=unit(0, 1), nb_interactions=1
    )
    hooks.update_student_embedding(student)
    assert np.allclose(student.embedding, unit(0, 1))


def test_student_embedding_normalizes_its_inputs():
    student = StudentProfile(pref_embedding=[5.0, 0.0], nb_interactions=0)
    hooks.update_student_embedding(student)
    assert np.allclose(student.embedding, [1, 0])


@pytest.mark.parametrize(
    ("nb_interactions", "pref_weight"),
    [(0, 1.0), (1, 0.75), (3, 0.625), (9, 0.55)],
)
def test_student_embedding_blends_with_learning_rate(nb_interactions, pref_weight):
    pref = unit(1, 0)
    inter = unit(0, 1)
    student = StudentProfile(
        pref_embedding=pref, inter_embedding=inter, nb_interactions=nb_interactions
    )

    hooks.update_student_embedding(student)

    expected = hooks._normalize(pref_weight * pref + (1 - pref_weight) * inter)
    assert np.allclose(student.embedding, expected)


def test_student_embedding_is_unit_after_blend():
    student = StudentProfile(
        pref_embedding=unit(1, 2), inter_embedding=unit(3, 1), nb_interactions=4
    )
    hooks.update_student_embedding(student)
    assert np.isclose(np.linalg.norm(student.embedding), 1)


def test_student_embedding_opposite_vectors_stay_on_preferences_side():
    # a >= 0.5 : les préférences ne sont jamais totalement écrasées
    student = StudentProfile(
        pref_embedding=unit(1, 0), inter_embedding=unit(-1, 0), nb_interactions=1
    )
    hooks.update_student_embedding(student)
    assert np.allclose(student.embedding, unit(1, 0))


# ==========================================
# 4. create_offer_string_feature
# ==========================================


def test_offer_feature_with_all_fields():
    offer = JobOffer(
        title="Developpeur",
        description="Une API.",
        skills=[
            JobSkill(skill=Skill(name="Python", slug="python")),
            JobSkill(skill=Skill(name="SQL", slug="sql")),
        ],
    )
    assert (
        hooks.create_offer_string_feature(offer)
        == "Role: Developpeur. Skills: Python, SQL. Description: Une API."
    )


def test_offer_feature_without_skills():
    offer = JobOffer(title="Developpeur", description="Une API.")
    assert (
        hooks.create_offer_string_feature(offer)
        == "Role: Developpeur. Description: Une API."
    )


def test_offer_feature_without_description():
    offer = JobOffer(title="Developpeur", description=None)
    assert hooks.create_offer_string_feature(offer) == "Role: Developpeur. "


# ==========================================
# 5. create_user_string_feature
# ==========================================


def test_user_feature_is_empty_for_staff():
    assert hooks.create_user_string_feature(User()) == ""


def test_user_feature_is_empty_for_empty_profile():
    assert hooks.create_user_string_feature(make_user()) == ""


def test_user_feature_with_roles():
    user = make_user(desired_roles=["Backend", "Data"])
    assert "Role: Backend, Data." in hooks.create_user_string_feature(user)


def test_user_feature_with_null_roles_does_not_crash():
    user = make_user(desired_roles=None, bio="Bonjour")
    assert "Role:" not in hooks.create_user_string_feature(user)


def test_user_feature_without_roles_has_no_role_section():
    user = make_user(skills=[StudentSkill(skill=Skill(name="Python", slug="python"))])
    assert "Role:" not in hooks.create_user_string_feature(user)


def test_user_feature_with_skills():
    user = make_user(
        desired_roles=["Backend"],
        skills=[
            StudentSkill(skill=Skill(name="Python", slug="python")),
            StudentSkill(skill=Skill(name="SQL", slug="sql")),
        ],
    )
    assert "Skills: Python, SQL." in hooks.create_user_string_feature(user)


def test_user_feature_with_work_experience():
    user = make_user(
        desired_roles=["Backend"],
        work_experiences=[WorkExperience(title="Stage API", description="FastAPI")],
    )
    feature = hooks.create_user_string_feature(user)
    assert "Description:" in feature
    assert "Stage API" in feature
    assert "FastAPI" in feature


def test_user_feature_with_education():
    user = make_user(
        desired_roles=["Backend"],
        education=[
            Education(
                title="Ecole 42",
                degree="RNCP7",
                field_of_study="Informatique",
                description="Peer learning",
            )
        ],
    )
    feature = hooks.create_user_string_feature(user)
    assert "Description:" in feature
    for text in ("Ecole 42", "RNCP7", "Informatique", "Peer learning"):
        assert text in feature


def test_user_feature_with_experience_and_education_uses_both_titles():
    user = make_user(
        desired_roles=["Backend"],
        work_experiences=[WorkExperience(title="Stage API")],
        education=[Education(title="Ecole 42")],
    )
    feature = hooks.create_user_string_feature(user)
    assert "Stage API" in feature
    assert "Ecole 42" in feature


def test_user_feature_with_optional_fields_missing():
    user = make_user(
        desired_roles=["Backend"],
        work_experiences=[WorkExperience(title="Stage API")],
        education=[Education(title="Ecole 42")],
    )
    assert "None" not in hooks.create_user_string_feature(user)


# ==========================================
# 6. Calcul des embeddings avec le modèle
# ==========================================


def test_create_offer_embedding_encodes_the_offer(ml_model):
    offer = JobOffer(title="Developpeur", description="Une API.")

    hooks.create_offer_embedding(offer, fake_request(ml_model))

    assert ml_model.calls == ["Role: Developpeur. Description: Une API."]
    assert offer.embedding.shape == (384,)


def test_create_user_embedding_ignores_staff(ml_model):
    hooks.create_user_embedding(User(), fake_request(ml_model))
    assert ml_model.calls == []


def test_create_user_embedding_does_not_encode_empty_profile(ml_model):
    user = make_user()

    hooks.create_user_embedding(user, fake_request(ml_model))

    assert ml_model.calls == []
    assert user.student_profile.pref_embedding is None
    assert user.student_profile.embedding is None


def test_create_user_embedding_clears_preferences_of_emptied_profile(ml_model):
    inter = ml_model.encode("interactions")
    user = make_user(
        pref_embedding=ml_model.encode("ancien profil"),
        inter_embedding=inter,
        nb_interactions=1,
    )
    ml_model.calls.clear()

    hooks.create_user_embedding(user, fake_request(ml_model))

    profile = user.student_profile
    assert ml_model.calls == []
    assert profile.pref_embedding is None
    assert np.allclose(profile.embedding, inter)


def test_create_user_embedding_updates_both_embeddings(ml_model):
    user = make_user(desired_roles=["Backend"], nb_interactions=0)

    hooks.create_user_embedding(user, fake_request(ml_model))

    profile = user.student_profile
    assert len(ml_model.calls) == 1
    assert profile.pref_embedding.shape == (384,)
    assert np.allclose(profile.embedding, profile.pref_embedding)


def test_create_user_embedding_keeps_interactions_part(ml_model):
    inter = ml_model.encode("interactions")
    user = make_user(
        desired_roles=["Backend"], inter_embedding=inter, nb_interactions=3
    )

    hooks.create_user_embedding(user, fake_request(ml_model))

    profile = user.student_profile
    assert not np.allclose(profile.embedding, profile.pref_embedding)
    assert not np.allclose(profile.embedding, inter)
