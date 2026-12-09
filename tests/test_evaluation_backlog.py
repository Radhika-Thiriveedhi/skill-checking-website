"""Unit tests for evaluation queue backlog counting."""
from app.services.evaluation_service import get_evaluation_backlog_counts


def test_get_evaluation_backlog_counts(app):
    with app.app_context():
        backlog = get_evaluation_backlog_counts()
        assert backlog["total_queue"] == backlog["pending_submissions"] + backlog["pending_attempts"]
        assert backlog["pending_submissions"] >= 1
