"""Scoring calculation and verification tier helpers."""


def calculate_percentage(score: float, max_score: float) -> float:
    """Compute rounded percentage safely avoiding division by zero."""
    if not max_score or max_score <= 0:
        return 0.0
    pct = (float(score) / float(max_score)) * 100.0
    return round(max(0.0, min(pct, 100.0)), 1)


def determine_verification_level(percentage: float) -> str:
    """Map overall practical/assessment percentage into a verification tier."""
    if percentage >= 90.0:
        return "Expert"
    if percentage >= 80.0:
        return "Proficient"
    if percentage >= 70.0:
        return "Practitioner"
    return "Foundational"


def determine_badge_title(skill_name: str, level: str) -> str:
    """Format a polished badge title for verified skill credentials."""
    return f"Verified {skill_name} · {level}"


def grade_label(percentage: float) -> str:
    """Return human-readable qualitative band for score percentage."""
    if percentage >= 90:
        return "Distinction"
    if percentage >= 80:
        return "Strong Proficiency"
    if percentage >= 70:
        return "Competent"
    if percentage >= 55:
        return "Developing"
    return "Needs Practice"



def passing_margin(score: float, passing_marks: float) -> dict:
    """Return signed margin and pass boolean relative to passing threshold."""
    delta = round(float(score) - float(passing_marks), 2)
    return {"passed": delta >= 0.0, "margin": delta}


def aggregate_rubric_totals(criteria_rows: list[dict]) -> dict:
    """Compute awarded sum, max sum, and rounded percentage from rubric items."""
    awarded = sum(float(item.get("awarded_marks", 0)) for item in criteria_rows)
    max_total = sum(float(item.get("max_marks", 0)) for item in criteria_rows)
    return {
        "awarded": round(awarded, 2),
        "max_total": round(max_total, 2),
        "percentage": calculate_percentage(awarded, max_total),
    }
