"""Unit tests for verification tier distribution."""
from app.services.verification_service import get_verification_tier_distribution


def test_verification_tier_distribution(app):
    with app.app_context():
        dist = get_verification_tier_distribution()
        assert set(dist.keys()) == {"Foundational", "Practitioner", "Proficient", "Expert"}
        assert sum(dist.values()) >= 1
