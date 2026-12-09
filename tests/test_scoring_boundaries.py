"""Boundary tests for verification levels, score clamping, and percentage math."""
from app.utils.scoring_helpers import (
    aggregate_rubric_totals,
    calculate_percentage,
    determine_verification_level,
    grade_label,
    passing_margin,
)


def test_verification_level_exact_tier_cutoffs():
    assert determine_verification_level(90.0) == "Expert"
    assert determine_verification_level(89.9) == "Proficient"
    assert determine_verification_level(80.0) == "Proficient"
    assert determine_verification_level(79.9) == "Practitioner"
    assert determine_verification_level(70.0) == "Practitioner"
    assert determine_verification_level(65.0) == "Foundational"
