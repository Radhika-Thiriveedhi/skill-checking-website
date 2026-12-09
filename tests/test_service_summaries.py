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
