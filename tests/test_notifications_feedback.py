"""Tests for in-app notification center and mentor feedback delivery."""
from app.models import Feedback, Notification, User
from app.services.notification_service import create_notification
from extensions import db
from tests.conftest import login_as


def test_notifications_mark_read_and_mark_all_read(client, app):
    with app.app_context():
        cand = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        n1 = create_notification(cand.id, "Check Notice", "Body 1", commit=True)
        cand_id, n1_id = cand.id, n1.id

    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    client.post(f"/notifications/{n1_id}/read", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Notification, n1_id).is_read is True

    client.post("/notifications/mark-all-read", follow_redirects=True)
    with app.app_context():
        assert Notification.query.filter_by(user_id=cand_id, is_read=False).count() == 0


def test_send_and_mark_feedback_read_workflow(client, app):
    with app.app_context():
        recipient = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        rec_id = recipient.id

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    resp = client.post(
        "/feedback/submit",
        data={
            "recipient_id": rec_id,
            "category": "mentorship",
            "rating": "5",
            "subject": "Strong Error Handling",
            "message": "Your retry queue implementation handles backoff cleanly.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200 and b"Feedback sent" in resp.data

    with app.app_context():
        fb = Feedback.query.filter_by(subject="Strong Error Handling").first()
        assert fb is not None and fb.is_read is False
        fb_id = fb.id

    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    client.post(f"/feedback/{fb_id}/read", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Feedback, fb_id).is_read is True
