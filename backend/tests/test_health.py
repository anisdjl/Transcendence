"""
Tests de la route /api/health et du blocage des routes pendant le démarrage.

Les tests ne lancent pas le lifespan : sans statut, le serveur est prêt.
"""

import pytest

from app.main import app

HEALTH_URL = "/api/health"
OTHER_URL = "/api/profile"


def set_status(monkeypatch, status):
    monkeypatch.setattr(app.state, "startup_status", status, raising=False)


def test_health_is_ready_without_lifespan(client):
    response = client.get(HEALTH_URL)

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


@pytest.mark.parametrize(
    ("status", "code"),
    [
        pytest.param("ready", 200, id="ready"),
        pytest.param("starting", 503, id="starting"),
        pytest.param("error", 500, id="error"),
    ],
)
def test_health_reports_startup_status(client, monkeypatch, status, code):
    set_status(monkeypatch, status)

    response = client.get(HEALTH_URL)

    assert response.status_code == code
    assert response.json() == {"status": status}


@pytest.mark.parametrize("status", ["starting", "error"])
def test_other_routes_answer_503_until_ready(client, monkeypatch, status):
    set_status(monkeypatch, status)

    response = client.get(OTHER_URL)

    assert response.status_code == 503
    assert response.json() == {"detail": f"Server {status}"}
    assert response.headers["retry-after"] == "5"


def test_other_routes_are_served_once_ready(client, monkeypatch):
    set_status(monkeypatch, "ready")

    response = client.get(OTHER_URL)

    assert response.status_code != 503
