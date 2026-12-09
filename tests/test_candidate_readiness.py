"""Regression tests for candidate readiness services, APIs, and URL normalization."""
from app.models import Skill, User
from app.services.candidate_service import compute_candidate_readiness_score, get_verified_skill_ratio
from tests.conftest import login_as


def test_compute_candidate_readiness_and_skill_ratio(app):
    with app.app_context():
        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        readiness = compute_candidate_readiness_score(rohan.id)
        assert readiness["candidate_id"] == rohan.id
        assert 0 <= readiness["readiness_score"] <= 100
        assert readiness["tier"] in ("Verified Ready", "In Progress")

        ratio = get_verified_skill_ratio(rohan.id)
        assert ratio["claimed"] >= ratio["verified"] >= 0
