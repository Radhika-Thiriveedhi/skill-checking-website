"""End-to-end verification, certification, and governance workflows."""
import io
from app.models import Certificate, PracticalTask, ProjectSubmission, SkillVerification
from tests.conftest import login_as


def test_e2e_candidate_to_certified_verification_journey(client, app):
    # 1. Candidate signs up
    reg = client.post(
        "/auth/register/candidate",
        data={
            "full_name": "Neha Kapoor",
            "username": "neha_kapoor",
            "email": "neha.kapoor@example.com",
            "headline": "Backend Craft Engineer",
            "location": "Mumbai",
            "password": "Password@123",
            "confirm_password": "Password@123",
        },
        follow_redirects=True,
    )
    assert reg.status_code == 200

    # 2. Candidate submits practical challenge source file
    with app.app_context():
        task_id = PracticalTask.query.first().id

    sub_res = client.post(
        f"/submissions/submit/{task_id}",
        data={
            "task_id": task_id,
            "title": "Neha E2E Service Submission",
            "tech_stack": "Python, Flask",
            "github_url": "https://github.com/neha/e2e",
            "summary": "Deterministic API craft implementation.",
            "project_file": (io.BytesIO(b"print('ok')\n"), "app.py"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert sub_res.status_code == 200

    with app.app_context():
        sub = ProjectSubmission.query.filter_by(title="Neha E2E Service Submission").first()
        sub_id = sub.id
        cand_id = sub.candidate_id

    # 3. Evaluator approves & auto-verifies skill + certificate
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    ev_res = client.post(
        f"/evaluations/review/{sub_id}",
        data={
            "criterion_score_1": "28",
            "criterion_score_2": "24",
            "criterion_score_3": "20",
            "criterion_score_4": "14",
            "criterion_score_5": "9",
            "decision": "approved",
            "verify_skill": "y",
            "verification_level": "auto",
            "summary_comments": "Excellent architecture and automated tests.",
        },
        follow_redirects=True,
    )
    assert ev_res.status_code == 200 and b"95.0%" in ev_res.data

    with app.app_context():
        cert = Certificate.query.filter_by(candidate_id=cand_id, is_valid=True).first()
        assert cert is not None and cert.level == "Expert"
        cert_code = cert.certificate_code

    # 4. Public verification passes
    client.get("/auth/logout")
    pub = client.get(f"/certificates/api/verify/{cert_code}")
    assert pub.status_code == 200 and pub.get_json()["valid"] is True


def test_e2e_admin_governance_org_onboarding_and_role_change(client, app):
    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")
    client.post(
        "/organizations/add",
        data={
            "name": "Malabar Tech Guild",
            "industry": "Software Craft",
            "location": "Kochi",
            "contact_email": "guild@malabar.example.com",
            "description": "Peer engineering reviews.",
        },
        follow_redirects=True,
    )
    login_as(client, "admin@skillproof.io", "Admin@123")
    with app.app_context():
        from app.models import User

        dev_user = User.query.filter_by(email="dev.kulkarni@example.com").first()
        dev_id = dev_user.id
    res = client.post(f"/admin/users/{dev_id}/role", data={"role": "evaluator"}, follow_redirects=True)
    assert res.status_code == 200 and b"Evaluator" in res.data
    assert client.get("/admin/api/overview").status_code == 200


def test_e2e_admin_cannot_self_deactivate(client, app):
    login_as(client, "admin@skillproof.io", "Admin@123")
    with app.app_context():
        from app.models import User

        admin_user = User.query.filter_by(email="admin@skillproof.io").first()
        admin_id = admin_user.id
    res = client.post(f"/admin/users/{admin_id}/toggle", follow_redirects=True)
    assert b"cannot deactivate your own active admin account" in res.data
