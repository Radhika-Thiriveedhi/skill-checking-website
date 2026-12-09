"""Regression tests ensuring macro-consolidated role dashboards and forms render cleanly."""
from tests.conftest import login_as


def test_all_four_role_dashboards_render_without_jinja_errors(client):
    accounts = [
        ("rohan.deshmukh@example.com", "Candidate@123", b"Candidate Workspace"),
        ("arjun.menon@kaverisystems.in", "Evaluator@123", b"Evaluator Workbench"),
        ("meera.nair@kaverisystems.in", "OrgAdmin@123", b"Organization Console"),
        ("admin@skillproof.io", "Admin@123", b"Super Admin Governance"),
    ]
    for email, pwd, heading in accounts:
        res = login_as(client, email, pwd)
        assert res.status_code == 200 and heading in res.data



def test_macro_consolidated_forms_render_200(client):
    login_as(client, "admin@skillproof.io", "Admin@123")
    for route in (
        "/assessments/create",
        "/organizations/add",
        "/skills/add",
        "/assignments/assign",
        "/feedback/submit",
        "/profile/edit",
        "/submissions/submit",
    ):
        assert client.get(route).status_code == 200
