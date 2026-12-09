"""Role-based access control matrix across SkillProof blueprints."""
from tests.conftest import login_as


def test_anonymous_visitors_redirect_to_login_on_protected_routes(client):
    for path in (
        "/dashboard/",
        "/assessments/",
        "/evaluations/queue",
        "/submissions/",
        "/admin/users",
    ):
        resp = client.get(path, follow_redirects=False)
        assert resp.status_code == 302
        assert "/auth/login" in resp.headers.get("Location", "")


def test_candidate_blocked_from_evaluator_and_admin_endpoints(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    for path in (
        "/assessments/create",
        "/assignments/assign",
        "/evaluations/queue",
        "/tasks/create",
        "/candidates/search",
        "/admin/organizations",
        "/admin/activity-logs",
    ):
        assert client.get(path).status_code == 403


def test_org_admin_and_evaluator_cannot_mutate_super_admin_controls(client):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    assert client.post("/admin/users/5/toggle").status_code == 403
    assert client.post("/admin/organizations/1/verify").status_code == 403

    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")
    assert client.get("/dashboard/admin").status_code == 403
    assert client.post("/admin/users/5/role", data={"role": "evaluator"}).status_code == 403
