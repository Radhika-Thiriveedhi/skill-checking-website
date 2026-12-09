"""End-to-end runtime verification script for SkillProof Flask app."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import create_app
from app.models import Assessment, Organization, Skill, SkillVerification, User
from migrations.seed import seed_demo_data


def run_smoke_verification() -> dict:
    app = create_app("testing")
    with app.app_context():
        from extensions import db

        db.create_all()
        seed_demo_data()
        summary = {
            "users": User.query.count(),
            "skills": Skill.query.count(),
            "organizations": Organization.query.count(),
            "assessments": Assessment.query.count(),
            "verifications": SkillVerification.query.count(),
        }

    client = app.test_client()
    assert client.get("/health").status_code == 200
    assert client.get("/api/overview").status_code == 200
    assert client.get("/skills/api/list").status_code == 200
    assert client.get("/skills/api/categories").status_code == 200
    login_resp = client.post(
        "/auth/login",
        data={"email": "admin@skillproof.io", "password": "Admin@123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    assert client.get("/admin/api/overview").status_code == 200
    assert client.get("/evaluations/api/rubric-presets").status_code == 200
    return summary


if __name__ == "__main__":
    stats = run_smoke_verification()
    print(f"SkillProof smoke verification passed: {stats}")
