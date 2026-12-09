"""Assessment and practical task authoring services."""

import json
from extensions import db
from app.models.assessment import Assessment
from app.models.practical_task import PracticalTask
from app.services.notification_service import log_activity
from app.utils.constants import RUBRIC_PRESETS
from app.utils.date_helpers import add_days
from app.utils.validators import unique_slug


def create_assessment(form_data: dict, creator_id: int) -> Assessment:
    """Create an assessment owned by an evaluator or admin."""
    org_id = form_data.get("organization_id") or None
    if org_id == 0:
        org_id = None

    assessment = Assessment(
        title=form_data["title"].strip(),
        slug=unique_slug(Assessment, form_data["title"]),
        skill_id=int(form_data["skill_id"]),
        organization_id=org_id,
        created_by=creator_id,
        difficulty=form_data.get("difficulty", "Intermediate"),
        duration_minutes=int(form_data.get("duration_minutes", 30)),
        total_marks=int(form_data.get("total_marks", 100)),
        passing_marks=int(form_data.get("passing_marks", 65)),
        description=(form_data.get("description") or "").strip(),
        instructions=(form_data.get("instructions") or "").strip()
        or "Read each question carefully. Objective questions are auto-graded upon submission.",
        is_published=bool(form_data.get("is_published", True)),
        allow_retake=bool(form_data.get("allow_retake", True)),
    )
    db.session.add(assessment)
    db.session.flush()
    log_activity(creator_id, "created_assessment", "assessment", assessment.id, assessment.title)
    db.session.commit()
    return assessment


def update_assessment(assessment: Assessment, form_data: dict, actor_id: int) -> Assessment:
    """Update assessment metadata and grading thresholds."""
    org_id = form_data.get("organization_id") or None
    if org_id == 0:
        org_id = None

    assessment.title = form_data["title"].strip()
    assessment.skill_id = int(form_data["skill_id"])
    assessment.organization_id = org_id
    assessment.difficulty = form_data.get("difficulty", assessment.difficulty)
    assessment.duration_minutes = int(form_data.get("duration_minutes", assessment.duration_minutes))
    assessment.total_marks = int(form_data.get("total_marks", assessment.total_marks))
    assessment.passing_marks = int(form_data.get("passing_marks", assessment.passing_marks))
    assessment.description = (form_data.get("description") or "").strip()
    assessment.instructions = (form_data.get("instructions") or "").strip()
    assessment.is_published = bool(form_data.get("is_published", True))
    assessment.allow_retake = bool(form_data.get("allow_retake", True))
    log_activity(actor_id, "updated_assessment", "assessment", assessment.id, assessment.title)
    db.session.commit()
    return assessment


def create_practical_task(form_data: dict, creator_id: int) -> PracticalTask:
    """Create a hands-on practical project challenge with rubric criteria."""
    assessment_id = form_data.get("assessment_id") or None
    if assessment_id == 0:
        assessment_id = None
    org_id = form_data.get("organization_id") or None
    if org_id == 0:
        org_id = None

    preset_key = form_data.get("rubric_preset", "default")
    rubric = RUBRIC_PRESETS.get(preset_key, RUBRIC_PRESETS["default"])
    deadline_days = int(form_data.get("deadline_days", 7))

    task = PracticalTask(
        title=(form_data["title"] or "").strip(),
        description=(form_data["description"] or "").strip(),
        instructions=(form_data["instructions"] or "").strip(),
        deliverables=(form_data.get("deliverables") or "").strip()
        or "GitHub repository link, source code archive, and clear README.",
        skill_id=int(form_data["skill_id"]),
        assessment_id=assessment_id,
        organization_id=org_id,
        created_by=creator_id,
        difficulty=form_data.get("difficulty", "Intermediate"),
        max_score=int(form_data.get("max_score", 100)),
        deadline_days=deadline_days,
        due_date=add_days(deadline_days),
        rubric_template_json=json.dumps(rubric),
    )
    db.session.add(task)
    db.session.flush()
    log_activity(creator_id, "created_practical_task", "practical_task", task.id, task.title)
    db.session.commit()
    return task



def get_assessment_completion_metrics() -> dict:
    """Return total, published, and draft assessment counts."""
    total = Assessment.query.count()
    published = Assessment.query.filter_by(is_published=True).count()
    return {"total": total, "published": published, "draft": total - published}



def validate_rubric_weights(criteria: list[dict]) -> tuple[bool, int]:
    """Check that practical task rubric criteria have positive integer weights summing to 100."""
    if not criteria:
        return False, 0
    weights = [int(item.get("max_marks", 0)) for item in criteria]
    if any(w <= 0 for w in weights):
        return False, sum(weights)
    total = sum(weights)
    return total == 100, total
