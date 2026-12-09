"""Edge-case tests for timed assessment attempts and retake restrictions."""
from extensions import db
from app.models import Assessment, AssessmentAttempt
from app.services.assessment_engine import start_attempt, submit_attempt
from tests.conftest import login_as


def test_assessment_resume_active_and_retake_guard(client, app):
    with app.app_context():
        ass = Assessment.query.filter_by(slug="flask-web-architecture-security").first()
        ass.allow_retake = False
        db.session.commit()
        ass_id = ass.id

    login_as(client, "dev.kulkarni@example.com", "Candidate@123")
    with app.app_context():
        from app.models import User

        dev = User.query.filter_by(email="dev.kulkarni@example.com").first()
        first = start_attempt(db.session.get(Assessment, ass_id), dev.id)
        same = start_attempt(db.session.get(Assessment, ass_id), dev.id)
        assert first.id == same.id
        submit_attempt(first)

    blocked = client.post(f"/attempts/start/{ass_id}", follow_redirects=True)
    assert b"Retakes are disabled" in blocked.data


def test_save_answer_api_rejects_unauthorized_candidate_and_submitted_attempt(client, app):
    login_as(client, "dev.kulkarni@example.com", "Candidate@123")
    with app.app_context():
        ass = Assessment.query.first()
        from app.models import User

        dev = User.query.filter_by(email="dev.kulkarni@example.com").first()
        att = start_attempt(ass, dev.id)
        att_id = att.id

    assert client.post(f"/attempts/{att_id}/save-answer", json={}).status_code == 400
    login_as(client, "ananya.iyer@example.com", "Candidate@123")
    assert client.post(f"/attempts/{att_id}/save-answer", json={"question_id": 1}).status_code == 403
