"""Authentication, registration, demo login, and role-guard tests."""

from app.models.user import User
from tests.conftest import login_as


def test_home_and_login_pages_render(client):
    assert client.get("/").status_code == 200
    assert b"SkillProof" in client.get("/").data
    assert client.get("/auth/login").status_code == 200


def test_candidate_registration_and_login(client, app):
    resp = client.post(
        "/auth/register/candidate",
        data={
            "full_name": "Priya Verma",
            "username": "priya_verma",
            "email": "priya.verma@example.com",
            "headline": "Python & Flask Engineer",
            "location": "Delhi, India",
            "password": "Password@123",
            "confirm_password": "Password@123",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Candidate profile created" in resp.data

    with app.app_context():
        user = User.query.filter_by(email="priya.verma@example.com").first()
        assert user is not None
        assert user.role == "candidate"


def test_invalid_login_shows_error(client):
    resp = login_as(client, "rohan.deshmukh@example.com", "WrongPassword")
    assert b"Invalid email address or password" in resp.data


def test_role_guard_blocks_candidate_from_admin(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    resp = client.get("/admin/users")
    assert resp.status_code == 403


def test_all_primary_routes_render_across_roles(client):
    # Public routes
    for path in [
        "/", "/about", "/contact", "/skills/", "/skills/1",
        "/certificates/verify", "/auth/login", "/auth/register",
        "/auth/register/candidate", "/auth/register/evaluator",
        "/auth/forgot-password", "/profile/public/rohan_deshmukh",
    ]:
        assert client.get(path).status_code == 200, f"Public route failed: {path}"

    # Candidate routes
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    for path in [
        "/dashboard/candidate", "/profile/candidate", "/profile/edit",
        "/skills/candidate", "/assignments/", "/assessments/",
        "/attempts/history", "/attempts/start/1", "/attempts/1/result",
        "/tasks/", "/tasks/1", "/tasks/1/instructions",
        "/submissions/", "/submissions/submit", "/submissions/history",
        "/verification/", "/verification/history", "/certificates/",
        "/certificates/1", "/feedback/", "/feedback/submit",
        "/notifications/", "/reports/", "/reports/candidate",
    ]:
        assert client.get(path).status_code == 200, f"Candidate route failed: {path}"
    client.get("/auth/logout")

    # Evaluator routes
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    for path in [
        "/dashboard/evaluator", "/profile/evaluator", "/evaluations/queue",
        "/evaluations/1", "/evaluations/rubric", "/evaluations/history",
        "/assessments/1", "/assessments/1/preview", "/assessments/1/questions/",
        "/assessments/1/questions/add", "/tasks/create", "/candidates/",
        "/candidates/search", "/candidates/5", "/candidates/5/assessments",
        "/reports/assessment",
    ]:
        assert client.get(path).status_code == 200, f"Evaluator route failed: {path}"
    client.get("/auth/logout")

    # Super Admin & Org Admin routes
    login_as(client, "admin@skillproof.io", "Admin@123")
    for path in [
        "/dashboard/admin", "/dashboard/organization",
        "/organizations/", "/organizations/1", "/organizations/1/members",
        "/admin/users", "/admin/organizations", "/admin/assessments",
        "/admin/submissions", "/admin/verifications", "/admin/activity-logs",
        "/reports/organization",
    ]:
        assert client.get(path).status_code == 200, f"Admin route failed: {path}"



def test_role_switch_via_login_helper(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/dashboard/candidate").status_code == 200
    login_as(client, "admin@skillproof.io", "Admin@123")
    assert client.get("/dashboard/admin").status_code == 200



def test_duplicate_registration_and_deactivated_login_blocked(client, app):
    from extensions import db

    dup = client.post(
        "/auth/register/candidate",
        data={
            "full_name": "Duplicate User",
            "username": "rohan_deshmukh",
            "email": "unique_new@example.com",
            "password": "Password@123",
            "confirm_password": "Password@123",
        },
        follow_redirects=True,
    )
    assert b"already taken" in dup.data

    with app.app_context():
        user = User.query.filter_by(email="ananya.iyer@example.com").first()
        user.is_active = False
        db.session.commit()

    blocked = login_as(client, "ananya.iyer@example.com", "Candidate@123")
    assert b"deactivated" in blocked.data



def test_password_reset_token_workflow_and_evaluator_signup(client, app):
    with app.app_context():
        from app.utils.token_generator import generate_reset_token

        tok = generate_reset_token("dev.kulkarni@example.com")

    reset_res = client.post(
        f"/auth/reset-password/{tok}",
        data={"password": "NewPass@2026", "confirm_password": "NewPass@2026"},
        follow_redirects=True,
    )
    assert reset_res.status_code == 200 and b"Password updated" in reset_res.data
    assert b"Dev Kulkarni" in login_as(client, "dev.kulkarni@example.com", "NewPass@2026").data
    client.get("/auth/logout", follow_redirects=True)

    eval_res = client.post(
        "/auth/register/evaluator",
        data={
            "full_name": "Kavya Nair",
            "username": "kavya_eval",
            "email": "kavya.eval@example.com",
            "title": "Principal QA Architect",
            "specialty": "Testing & Reliability",
            "organization_id": 0,
            "password": "Password@123",
            "confirm_password": "Password@123",
        },
        follow_redirects=True,
    )
    assert eval_res.status_code == 200 and b"Evaluator workspace ready" in eval_res.data
