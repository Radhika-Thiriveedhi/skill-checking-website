"""Unit tests for URL validation, slug deduplication, and score clamping."""
from app.models import Skill
from app.utils.validators import (
    slugify_text,
    unique_slug,
    validate_file_extension,
    validate_score_bounds,
    validate_url,
)


def test_url_extension_and_score_bounds(app):
    assert validate_url("https://github.com/org/repo") is True
    assert validate_url("javascript:alert(1)") is False
    assert validate_url("") is True
    assert validate_file_extension("code.py", {"py", "md"}) is True
    assert validate_file_extension("noext", {"py"}) is False
    assert validate_score_bounds(45, 30) == 30.0
    assert validate_score_bounds(-5, 30) == 0.0
    assert validate_score_bounds("bad", 30) == 0.0
    assert slugify_text("Python & Async!") == "python-async"


def test_unique_slug_increments_counter(app):
    with app.app_context():
        existing = Skill.query.first()
        slug2 = unique_slug(Skill, existing.name)
        assert slug2.startswith(existing.slug) and slug2 != existing.slug
