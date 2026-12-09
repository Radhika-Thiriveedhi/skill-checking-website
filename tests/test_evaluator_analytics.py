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
