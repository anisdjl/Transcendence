"""
Tests des routes /api/profile.
"""

import pytest

# ==========================================
# 1. Recalcul de l'embedding (PATCH /profile/edit)
# ==========================================


def edit_profile(client, cookies, **student_update):
    return client.patch(
        "/api/profile/edit",
        json={"student_update": student_update},
        cookies=cookies,
    )


def test_desired_roles_refresh_embedding(client, auth_cookies, ml_model):
    response = edit_profile(client, auth_cookies, desired_roles=["Backend"])

    assert response.status_code == 200
    assert ml_model.calls == ["Role: Backend."]


def test_skill_ids_refresh_embedding(client, auth_cookies, ml_model, skill):
    response = edit_profile(client, auth_cookies, skill_ids=[skill.id])

    assert response.status_code == 200
    assert ml_model.calls == ["Skills: Python."]


@pytest.mark.parametrize(
    "student_update",
    [{"bio": "Bonjour"}, {"first_name": "Ada"}, {"min_salary": 30000}],
    ids=["bio", "first_name", "min_salary"],
)
def test_other_fields_do_not_refresh_embedding(
    client, auth_cookies, ml_model, student_update
):
    response = edit_profile(client, auth_cookies, **student_update)

    assert response.status_code == 200
    assert ml_model.calls == []


def test_emptying_roles_clears_preferences_embedding(
    client, auth_cookies, test_user, db_session
):
    edit_profile(client, auth_cookies, desired_roles=["Backend"])
    profile = test_user.student_profile
    db_session.refresh(profile)
    assert profile.pref_embedding is not None

    response = edit_profile(client, auth_cookies, desired_roles=[])

    assert response.status_code == 200
    db_session.refresh(profile)
    assert profile.pref_embedding is None
    assert profile.embedding is None
