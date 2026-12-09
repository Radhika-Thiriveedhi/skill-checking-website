"""Tests for verified skill holder search and candidate query helpers."""
from app.models import Skill
from app.services.candidate_service import get_verified_skill_holders


def test_get_verified_skill_holders(app):
    with app.app_context():
        py_skill = Skill.query.filter_by(slug="python").first()
        holders = get_verified_skill_holders(py_skill.id)
        assert len(holders) >= 1
        assert any(u.username == "rohan_deshmukh" for u in holders)
