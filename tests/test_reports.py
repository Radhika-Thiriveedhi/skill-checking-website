"""Analytics dashboards, Chart.js JSON endpoints, and PDF report export tests."""

from app.models.assessment import Assessment
from app.models.user import User
from tests.conftest import login_as


def test_reports_views_chart_api_and_pdf_exports(client, app):
    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")

    assert client.get("/reports/").status_code == 200
    assert client.get("/reports/skills").status_code == 200
    assert client.get("/reports/organization").status_code == 200

    api_resp = client.get("/reports/api/charts")
    assert api_resp.status_code == 200
    payload = api_resp.get_json()
    assert "skills" in payload and len(payload["skills"]) > 0

    with app.app_context():
        cand = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        ass = Assessment.query.first()
        cand_id, ass_id = cand.id, ass.id

    cand_pdf = client.get(f"/reports/export/candidate/{cand_id}")
    assert cand_pdf.status_code == 200
    assert cand_pdf.data[:4] == b"%PDF"

    ass_pdf = client.get(f"/reports/export/assessment/{ass_id}")
    assert ass_pdf.status_code == 200
    assert ass_pdf.data[:4] == b"%PDF"



def test_candidate_blocked_from_exporting_another_candidate_report(client, app):
    with app.app_context():
        other = User.query.filter_by(email="ananya.iyer@example.com").first()
        other_id = other.id

    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get(f"/reports/export/candidate/{other_id}").status_code == 403
    assert client.get("/reports/assessment").status_code == 403



def test_report_dashboard_renders_for_candidate(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/reports/candidate").status_code == 200
    assert client.get("/reports/candidate/999999").status_code == 403
