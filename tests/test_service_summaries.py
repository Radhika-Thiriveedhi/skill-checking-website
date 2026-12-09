"""Unit tests for Batch 2 service aggregation and readiness helpers."""
from app.models import Organization, ProjectSubmission, User
from app.services.assessment_service import validate_rubric_weights
from app.services.organization_service import get_organization_readiness_summary
from app.services.submission_service import summarize_submission_bundle


def test_organization_readiness_and_submission_bundle_summary(app):
    with app.app_context():
        org = Organization.query.first()
        readiness = get_organization_readiness_summary(org.id)
        assert "active_evaluators" in readiness and "is_ready" in readiness
        assert readiness["assessments_count"] >= 1

        sub = ProjectSubmission.query.first()
        bundle = summarize_submission_bundle(sub)
        assert bundle["submission_id"] == sub.id
        assert bundle["version"] >= 1
        assert validate_rubric_weights([{"max_marks": 60}, {"max_marks": 40}]) == (True, 100)
        assert validate_rubric_weights([]) == (False, 0)
        assert validate_rubric_weights([{"max_marks": -5}]) == (False, -5)



def test_verification_timeline_certificates_and_notification_summary(app):
    from app.services.certificate_service import count_valid_certificates_for_skill, list_certificates_by_status
    from app.services.notification_service import get_unread_summary
    from app.services.verification_service import summarize_candidate_timeline

    with app.app_context():
        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        timeline = summarize_candidate_timeline(rohan.id)
        assert isinstance(timeline, list) and len(timeline) >= 1
        assert "verification_code" in timeline[0]

        valid_certs = list_certificates_by_status(is_valid=True, limit=10)
        assert len(valid_certs) >= 1
        assert count_valid_certificates_for_skill(valid_certs[0].skill_id) >= 1

        notif = get_unread_summary(rohan.id)
        assert notif["total"] == notif["unread"] + notif["read"]



def test_certificate_revoked_status_query_handles_empty(app):
    from app.services.certificate_service import list_certificates_by_status

    with app.app_context():
        revoked = list_certificates_by_status(is_valid=False, limit=5)
        assert isinstance(revoked, list)



def test_validate_rubric_weights_rejects_partial_sum():
    assert validate_rubric_weights([{"max_marks": 50}, {"max_marks": 30}]) == (False, 80)
