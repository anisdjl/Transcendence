"""
Tests de l'import de l'avatar 42 (import_42_profile_picture).

Le CDN de 42 refuse les requêtes anonymes : le jeton 42 de l'utilisateur
doit être envoyé en Bearer, et seulement vers un hôte 42.
"""

import httpx
import pytest

from app.models import User
from app.services import profile_picture

AVATAR_URL = "https://cdn.intra.42.fr/users/abc/large_stud42.jpg"
PROFILE = {"image": {"link": AVATAR_URL, "versions": {"large": AVATAR_URL}}}


@pytest.fixture
def saved(monkeypatch):
    calls = []
    monkeypatch.setattr(
        profile_picture,
        "save_profile_picture",
        lambda user, data, db: calls.append(data),
    )
    return calls


def client_answering(status_code, seen_requests):
    def handler(request):
        seen_requests.append(request)
        return httpx.Response(status_code, content=b"image-bytes")

    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


@pytest.mark.anyio
async def test_sends_the_42_token_and_saves_the_avatar(saved):
    seen = []
    async with client_answering(200, seen) as client:
        await profile_picture.import_42_profile_picture(
            client, PROFILE, User(id=1), db=None, access_token="tok42"
        )

    assert seen[0].headers["authorization"] == "Bearer tok42"
    assert saved == [b"image-bytes"]


@pytest.mark.anyio
async def test_refused_download_saves_nothing(saved):
    seen = []
    async with client_answering(403, seen) as client:
        await profile_picture.import_42_profile_picture(
            client, PROFILE, User(id=1), db=None, access_token="tok42"
        )

    assert saved == []


@pytest.mark.anyio
async def test_user_with_a_picture_is_not_downloaded_again(saved):
    seen = []
    async with client_answering(200, seen) as client:
        await profile_picture.import_42_profile_picture(
            client,
            PROFILE,
            User(id=1, profile_picture="x.png"),
            db=None,
            access_token="tok42",
        )

    assert seen == []
    assert saved == []


@pytest.mark.anyio
async def test_token_is_never_sent_outside_42(saved):
    seen = []
    profile = {"image": {"link": "https://evil.example.com/a.jpg"}}
    async with client_answering(200, seen) as client:
        await profile_picture.import_42_profile_picture(
            client, profile, User(id=1), db=None, access_token="tok42"
        )

    assert seen == []
