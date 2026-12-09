"""Online assessment attempt lifecycle, auto-save, and objective auto-grading tests."""

from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_attempt import AssessmentAttempt
from tests.conftest import login_as


def test_candidate_takes_and_submits_timed_assessment(client, app):
    login_as(client, "dev.kulkarni@example.com", "Candidate@123")
    with app.app_context():
        ass = Assessment.query.filter_by(slug="flask-web-architecture-security").first()
        ass_id = ass.id
        q1 = ass.questions[0]
        q2 = ass.questions[1]
        q1_correct_id = q1.correct_option.id
        q2_correct_id = q2.correct_option.id

    # Start attempt
    start_resp = client.post(f"/attempts/start/{ass_id}", follow_redirects=True)
    assert start_resp.status_code == 200

    with app.app_context():
        attempt = AssessmentAttempt.query.filter_by(assessment_id=ass_id).order_by(AssessmentAttempt.id.desc()).first()
        assert attempt is not None
        attempt_id = attempt.id

    # Save Q1 via JSON auto-save
    api_resp = client.post(
        f"/attempts/{attempt_id}/save-answer",
        json={"question_id": q1.id, "selected_option_id": q1_correct_id, "answer_text": ""},
    )
    assert api_resp.status_code == 200
    assert api_resp.get_json()["ok"] is True

    # Submit Q2 and finish
    finish_resp = client.post(
        f"/attempts/take/{attempt_id}?q=2",
        data={"question_id": q2.id, "selected_option_id": q2_correct_id, "nav_action": "finish"},
        follow_redirects=True,
    )
    assert finish_resp.status_code == 200
    assert b"100.0%" in finish_resp.data

    with app.app_context():
        refreshed = db.session.get(AssessmentAttempt, attempt_id)
        assert refreshed.passed is True
        assert refreshed.percentage == 100.0
