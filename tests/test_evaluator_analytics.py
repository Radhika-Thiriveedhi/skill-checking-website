"""Regression tests for evaluator telemetry, skill pass metrics, and assessment stats."""
from app.models import Assessment, Skill, User
from app.services.evaluation_service import get_decision_distribution, get_evaluator_average_score
from app.services.skill_service import get_skill_pass_summary
from tests.conftest import login_as


def test_evaluator_decision_distribution_and_mean_score(app):
    with app.app_context():
        dist = get_decision_distribution()
        assert sum(dist.values()) >= 1
        assert set(["approved", "needs_improvement", "rejected"]).issubset(dist.keys())

        ev = User.query.filter_by(email="arjun.menon@kaverisystems.in").first()
        mean_score = get_evaluator_average_score(ev.id)
        assert 0.0 <= mean_score <= 100.0
        assert get_evaluator_average_score(999999) == 0.0



def test_skill_pass_summary_handles_populated_and_missing_skill(app):
    with app.app_context():
        sk = Skill.query.first()
        summary = get_skill_pass_summary(sk.id)
        assert summary["skill_id"] == sk.id
        assert summary["verified_count"] >= 0

        missing = get_skill_pass_summary(999999)
        assert missing == {"skill_id": 999999, "verified_count": 0, "average_score": 0.0}



def test_evaluator_summary_api_rbac_and_payload(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/evaluations/api/summary").status_code == 403

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    res = client.get("/evaluations/api/summary")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["total"] >= 1
    assert "approved" in payload["decisions"]



def test_evaluator_telemetry_accessible_to_super_admin(client):
    login_as(client, "admin@skillproof.io", "Admin@123")
    res = client.get("/evaluations/api/summary")
    assert res.status_code == 200 and "my_average_percentage" in res.get_json()



def test_assessment_stats_api_metrics_and_404(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        ass_id = Assessment.query.first().id

    ok = client.get(f"/assessments/{ass_id}/api/stats")
    assert ok.status_code == 200
    data = ok.get_json()
    assert data["assessment_id"] == ass_id and data["question_count"] >= 1
    assert client.get("/assessments/999999/api/stats").status_code == 404



def test_assessment_stats_api_requires_authentication(client):
    assert client.get("/assessments/1/api/stats").status_code == 302



def test_format_iso_utc_handles_none_and_datetime():
    from datetime import datetime, timezone
    from app.utils.date_helpers import format_iso_utc

    assert format_iso_utc(None) == ""
    assert format_iso_utc(datetime(2026, 12, 9, 6, 30, 0, tzinfo=timezone.utc)) == "2026-12-09T06:30:00Z"
