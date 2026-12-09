"""Unit tests for scoring calculations, verification tiers, and rubric summation."""
from app.utils.scoring_helpers import (
    aggregate_rubric_totals,
    calculate_percentage,
    determine_badge_title,
    determine_verification_level,
    grade_label,
    passing_margin,
)


def test_scoring_tiers_and_rubric_aggregation():
    assert calculate_percentage(45, 50) == 90.0
    assert calculate_percentage(10, 0) == 0.0
    assert determine_verification_level(92.0) == "Expert"
    assert determine_verification_level(84.0) == "Proficient"
    assert determine_verification_level(72.0) == "Practitioner"
    assert determine_verification_level(50.0) == "Foundational"
    assert "Verified Python" in determine_badge_title("Python", "Expert")
    assert grade_label(95) == "Distinction"
    assert passing_margin(70, 65) == {"passed": True, "margin": 5.0}
    agg = aggregate_rubric_totals([{"awarded_marks": 27, "max_marks": 30}, {"awarded_marks": 18, "max_marks": 20}])
    assert agg == {"awarded": 45.0, "max_total": 50.0, "percentage": 90.0}
