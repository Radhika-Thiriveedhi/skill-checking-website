"""Shared pytest fixtures for SkillProof unit and integration tests."""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db
from migrations.seed import seed_demo_data


@pytest.fixture()
def app(tmp_path):
    """Create an isolated Flask app instance backed by in-memory SQLite."""
    application = create_app("testing")
    application.config.update(
        UPLOAD_FOLDER=str(tmp_path / "uploads"),
        RESUME_UPLOAD_FOLDER=str(tmp_path / "uploads" / "resumes"),
        SUBMISSION_UPLOAD_FOLDER=str(tmp_path / "uploads" / "submissions"),
        ATTACHMENT_UPLOAD_FOLDER=str(tmp_path / "uploads" / "attachments"),
        AVATAR_UPLOAD_FOLDER=str(tmp_path / "uploads" / "avatars"),
        EXPORT_FOLDER=str(tmp_path / "exports"),
        CANDIDATE_REPORT_DIR=str(tmp_path / "exports" / "candidate_reports"),
        ASSESSMENT_REPORT_DIR=str(tmp_path / "exports" / "assessment_reports"),
        CERTIFICATE_EXPORT_DIR=str(tmp_path / "exports" / "certificates"),
    )
    for key in (
        "RESUME_UPLOAD_FOLDER",
        "SUBMISSION_UPLOAD_FOLDER",
        "ATTACHMENT_UPLOAD_FOLDER",
        "AVATAR_UPLOAD_FOLDER",
        "CANDIDATE_REPORT_DIR",
        "ASSESSMENT_REPORT_DIR",
        "CERTIFICATE_EXPORT_DIR",
    ):
        os.makedirs(application.config[key], exist_ok=True)

    with application.app_context():
        db.create_all()
        seed_demo_data()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()


def login_as(client, email: str, password: str):
    """Ensure clean session before authenticating test client via /auth/login."""
    client.get("/auth/logout", follow_redirects=False)
    return client.post(
        "/auth/login",
        data={"email": email, "password": password, "remember_me": False},
        follow_redirects=True,
    )
