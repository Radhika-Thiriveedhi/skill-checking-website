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



def test_percentage_zero_denominator_and_grade_labels():
    assert calculate_percentage(10, 0) == 0.0
    assert calculate_percentage(50, 40) == 100.0
    assert grade_label(92) == "Distinction"
    assert grade_label(80) == "Strong Proficiency"
    assert grade_label(70) == "Competent"
    assert grade_label(60) == "Developing"
    assert grade_label(40) == "Needs Practice"
    assert passing_margin(40, 50) == {"passed": False, "margin": -10.0}
    assert aggregate_rubric_totals([]) == {"awarded": 0.0, "max_total": 0.0, "percentage": 0.0}
