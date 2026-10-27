"""Tests de l'envoi des CV : requêtes HTTP, fichiers et référence en base."""

from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.models import User
from app.routers import files
from app.routers.auth import create_access_token

UPLOAD_URL = "/api/post_files"
PDF_CONTENT = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


@pytest.fixture(autouse=True)
def cv_directory(tmp_path, monkeypatch):
    # Chaque test écrit dans son propre dossier, jamais dans le volume des CV.
    monkeypatch.setattr(files, "CV_DIRECTORY", tmp_path)
    return tmp_path


@pytest.fixture
def student_client(client, auth_cookies):
    client.cookies.set("access_token", auth_cookies["access_token"])
    return client


@pytest.mark.parametrize("original_filename", ["mon_cv.pdf", "../../autre.pdf"])
def test_upload_cv_saves_file_and_database_reference(
    student_client, db_session, test_user, cv_directory, original_filename
):
    response = student_client.post(
        UPLOAD_URL,
        files={"file": (original_filename, PDF_CONTENT, "application/pdf")},
    )

    assert response.status_code == 200
    filename = response.json()["filename"]
    assert Path(filename).name == filename
    assert Path(filename).suffix == ".pdf"
    assert UUID(Path(filename).stem).version == 4
    assert (cv_directory / filename).read_bytes() == PDF_CONTENT
    assert list(cv_directory.iterdir()) == [cv_directory / filename]

    # Relire la base évite de vérifier seulement l'affectation en mémoire.
    db_session.expire_all()
    assert test_user.student_profile.cv_file == filename


@pytest.mark.parametrize("authentication", ["missing", "invalid", "2fa_pending"])
def test_upload_cv_requires_authentication(
    client, test_user, db_session, cv_directory, authentication
):
    if authentication == "invalid":
        client.cookies.set("access_token", "invalid-token")
    elif authentication == "2fa_pending":
        token = create_access_token(
            data={"sub": str(test_user.id), "scope": "2fa_pending"}
        )
        client.cookies.set("access_token", token)

    response = client.post(
        UPLOAD_URL,
        files={"file": ("cv.pdf", PDF_CONTENT, "application/pdf")},
    )

    assert response.status_code == 401
    assert list(cv_directory.iterdir()) == []
    db_session.expire_all()
    assert test_user.student_profile.cv_file is None


def test_upload_cv_requires_student_profile(client, db_session, cv_directory):
    staff = User(login="cv_staff", email="cv_staff@example.com", role="staff")
    db_session.add(staff)
    db_session.commit()
    token = create_access_token(data={"sub": str(staff.id), "role": staff.role})
    client.cookies.set("access_token", token)

    response = client.post(
        UPLOAD_URL,
        files={"file": ("cv.pdf", PDF_CONTENT, "application/pdf")},
    )

    assert response.status_code == 403
    assert list(cv_directory.iterdir()) == []


@pytest.mark.parametrize("content_type", ["text/plain", "image/png"])
def test_upload_cv_rejects_non_pdf(
    student_client, db_session, test_user, cv_directory, content_type
):
    response = student_client.post(
        UPLOAD_URL,
        files={"file": ("cv.pdf", b"not a PDF", content_type)},
    )

    assert response.status_code == 415
    assert list(cv_directory.iterdir()) == []
    db_session.expire_all()
    assert test_user.student_profile.cv_file is None


@pytest.mark.parametrize("field_name", [None, "wrong_field"])
def test_upload_cv_requires_file_field(
    student_client, db_session, test_user, cv_directory, field_name
):
    upload = (
        {field_name: ("cv.pdf", PDF_CONTENT, "application/pdf")}
        if field_name is not None
        else None
    )
    response = student_client.post(UPLOAD_URL, files=upload)

    assert response.status_code == 422
    assert list(cv_directory.iterdir()) == []
    db_session.expire_all()
    assert test_user.student_profile.cv_file is None


def test_upload_cv_removes_new_file_when_commit_fails(
    student_client, db_session, test_user, cv_directory, monkeypatch
):
    old_filename = "ancien_cv.pdf"
    old_content = b"previous CV"
    (cv_directory / old_filename).write_bytes(old_content)
    test_user.student_profile.cv_file = old_filename
    db_session.commit()

    def fail_commit():
        raise SQLAlchemyError("simulated commit failure")

    monkeypatch.setattr(db_session, "commit", fail_commit)

    # TestClient relance par défaut les exceptions produites par la route.
    with pytest.raises(SQLAlchemyError, match="simulated commit failure"):
        student_client.post(
            UPLOAD_URL,
            files={"file": ("nouveau_cv.pdf", PDF_CONTENT, "application/pdf")},
        )

    assert list(cv_directory.iterdir()) == [cv_directory / old_filename]
    assert (cv_directory / old_filename).read_bytes() == old_content
    db_session.rollback()
    assert test_user.student_profile.cv_file == old_filename


def test_upload_cv_removes_partial_file_when_write_fails(
    student_client, db_session, test_user, cv_directory, monkeypatch
):
    @contextmanager
    def failing_open(destination, mode):
        with open(destination, mode) as output:

            def partial_write(content):
                output.write(content[:4])
                raise OSError("simulated write failure")

            yield SimpleNamespace(write=partial_write)

    monkeypatch.setattr(files, "open", failing_open, raising=False)

    with pytest.raises(OSError, match="simulated write failure"):
        student_client.post(
            UPLOAD_URL,
            files={"file": ("cv.pdf", PDF_CONTENT, "application/pdf")},
        )

    assert list(cv_directory.iterdir()) == []
    db_session.expire_all()
    assert test_user.student_profile.cv_file is None
