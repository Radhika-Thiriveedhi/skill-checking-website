"""Unit tests for assessment completion count helpers."""
from app.services.assessment_service import get_assessment_completion_metrics


def test_get_assessment_completion_metrics(app):
    with app.app_context():
        metrics = get_assessment_completion_metrics()
        assert metrics["total"] >= 2
        assert metrics["published"] + metrics["draft"] == metrics["total"]
