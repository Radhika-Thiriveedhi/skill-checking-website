"""JSON diagnostic API contract tests across SkillProof blueprints."""
from tests.conftest import login_as


def test_health_and_overview_json_apis(client):
    assert client.get("/health").get_json()["status"] == "ok"
    res = client.get("/api/overview")
    assert res.status_code == 200
    counts = res.get_json()["counts"]
    assert counts["skills"] >= 3 and counts["organizations"] >= 2


def test_skills_and_categories_json_apis(client):
    res = client.get("/skills/api/list")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 3
    cats = client.get("/skills/api/categories")
    assert cats.status_code == 200
    assert cats.get_json()["count"] >= 2


def test_assessments_list_json_api(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    res = client.get("/assessments/api/list")
    assert res.status_code == 200
    data = res.get_json()
    assert data["count"] >= 1
    assert all(a["is_published"] for a in data["assessments"])


def test_candidates_directory_json_api_rbac(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/candidates/api/list").status_code == 403
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    res = client.get("/candidates/api/list?verified_only=1")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 1


def test_organizations_list_and_stats_json_api(client):
    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")
    res = client.get("/organizations/api/list")
    assert res.status_code == 200 and res.get_json()["count"] >= 2
    st = client.get("/organizations/1/api/stats")
    assert st.status_code == 200 and "stats" in st.get_json()
    assert client.get("/organizations/99999/api/stats").status_code == 404


def test_public_certificate_verification_json_api(client):
    ok = client.get("/certificates/api/verify/SP-2026-PYT-7K9M")
    assert ok.status_code == 200 and ok.get_json()["valid"] is True
    missing = client.get("/certificates/api/verify/SP-2026-NOPE-0000")
    assert missing.status_code == 404 and missing.get_json()["valid"] is False


def test_verifications_list_json_api(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    res = client.get("/verification/api/list")
    assert res.status_code == 200 and res.get_json()["count"] >= 1


def test_admin_overview_json_api_enforces_rbac(client):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    assert client.get("/admin/api/overview").status_code == 403
    login_as(client, "admin@skillproof.io", "Admin@123")
    res = client.get("/admin/api/overview")
    assert res.status_code == 200 and res.get_json()["users"] >= 7



def test_notifications_feedback_and_tasks_api_endpoints(client):
    assert client.get("/notifications/api/unread-count").status_code == 302
    assert client.get("/feedback/api/summary").status_code == 302

    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    notif = client.get("/notifications/api/unread-count")
    assert notif.status_code == 200 and "unread" in notif.get_json()

    fb = client.get("/feedback/api/summary")
    assert fb.status_code == 200 and "received" in fb.get_json()

    tasks = client.get("/tasks/api/catalog")
    assert tasks.status_code == 200 and tasks.get_json()["count"] >= 3



def test_assignments_summary_api_rbac(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/assignments/api/summary").status_code == 403

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    res = client.get("/assignments/api/summary")
    assert res.status_code == 200 and "by_status" in res.get_json()



def test_dashboard_and_rubric_presets_api(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    dash = client.get("/dashboard/api/summary")
    assert dash.status_code == 200 and dash.get_json()["role"] == "candidate"
    assert client.get("/evaluations/api/rubric-presets").status_code == 403

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    presets = client.get("/evaluations/api/rubric-presets")
    assert presets.status_code == 200 and "python" in presets.get_json()["domains"]



def test_csv_export_endpoint_permissions_and_download(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/reports/export/skill-analysis.csv").status_code == 403

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    csv_res = client.get("/reports/export/skill-analysis.csv")
    assert csv_res.status_code == 200
    assert b"Skill,Category,Verified Candidates,Average Score %" in csv_res.data
