"""Assessment assignment scheduling and notification service."""

from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.services.notification_service import create_notification, log_activity
from app.utils.date_helpers import parse_date_input


def assign_assessment_to_candidate(
    assessment_id: int,
    candidate_id: int,
    assigned_by: int,
    organization_id: int | None = None,
    due_date_str: str = "",
    max_attempts: int = 2,
    notes: str = "",
) -> AssessmentAssignment:
    """Assign an assessment to a candidate and send a reactive alert."""
    assessment = db.session.get(Assessment, assessment_id)
    due_dt = parse_date_input(due_date_str)
    org_id = organization_id if organization_id and organization_id > 0 else (
        assessment.organization_id if assessment else None
    )

    assignment = AssessmentAssignment(
        assessment_id=assessment_id,
        candidate_id=candidate_id,
        assigned_by=assigned_by,
        organization_id=org_id,
        due_date=due_dt,
        max_attempts=int(max_attempts),
        status="assigned",
        notes=notes.strip(),
    )
    db.session.add(assignment)
    db.session.flush()

    title_name = assessment.title if assessment else "Skill Assessment"
    create_notification(
        user_id=candidate_id,
        title="New Assessment Assigned",
        message=f"You have been assigned '{title_name}'. Launch it from your dashboard.",
        category="assignment",
        link_url=f"/attempts/start/{assessment_id}",
    )
    log_activity(
        assigned_by,
        "assigned_assessment",
        "assessment_assignment",
        assignment.id,
        f"Assigned '{title_name}' to candidate #{candidate_id}",
    )
    db.session.commit()
    return assignment
