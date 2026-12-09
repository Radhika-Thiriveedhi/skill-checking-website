"""Assessment assignment and candidate notification tests."""

from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.models.notification import Notification
from app.models.user import User
from tests.conftest import login_as


def test_evaluator_assigns_assessment_to_candidate(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        ass = Assessment.query.filter_by(slug="relational-sql-modeling-window-analytics").first()
        cand = User.query.filter_by(email="dev.kulkarni@example.com").first()
        ass_id, cand_id = ass.id, cand.id

    resp = client.post(
        "/assignments/assign",
        data={
            "assessment_id": ass_id,
            "candidate_id": cand_id,
            "organization_id": 0,
            "due_date": "2026-12-30",
            "max_attempts": 2,
            "notes": "Please complete the SQL analytics check.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"SQL analytics check" in resp.data

    with app.app_context():
        assign = AssessmentAssignment.query.filter_by(assessment_id=ass_id, candidate_id=cand_id).first()
        assert assign is not None
        notif = Notification.query.filter_by(user_id=cand_id, category="assignment").first()
        assert notif is not None
