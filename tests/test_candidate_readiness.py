"""Comprehensive tests for candidate readiness scoring, history APIs, and URL validation."""
from app.models import Skill, User
from app.services.candidate_service import compute_candidate_readiness_score, get_verified_skill_ratio
from tests.conftest import login_as


def test_compute_candidate_readiness_and_skill_ratio(app):
    with app.app_context():
        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        readiness = compute_candidate_readiness_score(rohan.id)
        assert readiness["candidate_id"] == rohan.id
        assert 0 <= readiness["readiness_score"] <= 100
        assert readiness["tier"] in ("Verified Ready", "In Progress")

        ratio = get_verified_skill_ratio(rohan.id)
        assert ratio["claimed"] >= ratio["verified"] >= 0



def test_readiness_handles_unknown_candidate_id(app):
    with app.app_context():
        empty_score = compute_candidate_readiness_score(999999)
        assert empty_score["readiness_score"] == 0 and empty_score["tier"] == "In Progress"
        assert get_verified_skill_ratio(999999) == {"claimed": 0, "verified": 0, "verification_ratio": 0.0}



def test_candidate_readiness_and_attempt_history_apis(client):
    assert client.get("/candidates/api/readiness").status_code == 302
    assert client.get("/attempts/api/my-history").status_code == 302

    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    r_res = client.get("/candidates/api/readiness")
    assert r_res.status_code == 200
    r_json = r_res.get_json()
    assert r_json["role"] == "candidate" and "skill_coverage" in r_json

    h_res = client.get("/attempts/api/my-history")
    assert h_res.status_code == 200 and "attempts" in h_res.get_json()



def test_attempt_history_items_include_attempt_number(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    data = client.get("/attempts/api/my-history").get_json()
    for item in data["attempts"]:
        assert "attempt_number" in item and "percentage" in item



def test_skill_details_api_and_404(client, app):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        sk_id = Skill.query.first().id

    ok = client.get(f"/skills/{sk_id}/api/details")
    assert ok.status_code == 200
    body = ok.get_json()
    assert body["skill_id"] == sk_id and "passing_threshold" in body
    assert client.get("/skills/999999/api/details").status_code == 404



def test_normalize_github_url_cleans_trailing_slash_and_rejects_xss():
    from app.utils.validators import normalize_github_url

    assert normalize_github_url(" https://github.com/org/repo/ ") == "https://github.com/org/repo"
    assert normalize_github_url("javascript:alert(1)") == ""
    assert normalize_github_url("") == ""
