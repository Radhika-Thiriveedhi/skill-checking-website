"""Online assessment attempt lifecycle, timer enforcement, and auto-save engine."""

from datetime import timedelta
from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.candidate_answer import CandidateAnswer
from app.services.notification_service import create_notification, log_activity
from app.services.scoring_service import score_attempt
from app.utils.date_helpers import utc_now


def start_attempt(assessment: Assessment, candidate_id: int, assignment_id: int | None = None) -> AssessmentAttempt:
    """Resume an existing active attempt or create a new timed attempt."""
    active = AssessmentAttempt.query.filter_by(
        assessment_id=assessment.id, candidate_id=candidate_id, status="in_progress"
    ).first()
    if active:
        return active

    prior_count = AssessmentAttempt.query.filter_by(
        assessment_id=assessment.id, candidate_id=candidate_id
    ).count()

    assignment = None
    if assignment_id:
        assignment = db.session.get(AssessmentAssignment, assignment_id)
    else:
        assignment = AssessmentAssignment.query.filter_by(
            assessment_id=assessment.id, candidate_id=candidate_id
        ).first()

    if assignment and assignment.status == "assigned":
        assignment.status = "in_progress"

    started = utc_now()
    expires = started + timedelta(minutes=max(5, assessment.duration_minutes))

    attempt = AssessmentAttempt(
        assessment_id=assessment.id,
        assignment_id=assignment.id if assignment else None,
        candidate_id=candidate_id,
        attempt_number=prior_count + 1,
        status="in_progress",
        started_at=started,
        expires_at=expires,
        max_score=float(assessment.computed_total_marks or assessment.total_marks or 100),
    )
    db.session.add(attempt)
    db.session.flush()
    log_activity(candidate_id, "started_assessment", "assessment_attempt", attempt.id, assessment.title)
    db.session.commit()
    return attempt


def save_candidate_answer(
    attempt: AssessmentAttempt,
    question_id: int,
    selected_option_id: int | None = None,
    answer_text: str = "",
) -> CandidateAnswer:
    """Persist or update a candidate's response for a specific question."""
    answer = CandidateAnswer.query.filter_by(attempt_id=attempt.id, question_id=question_id).first()
    if not answer:
        answer = CandidateAnswer(attempt_id=attempt.id, question_id=question_id)
        db.session.add(answer)

    if selected_option_id:
        answer.selected_option_id = int(selected_option_id)
    if answer_text is not None:
        answer.answer_text = answer_text.strip()
    answer.saved_at = utc_now()
    db.session.commit()
    return answer


def submit_attempt(attempt: AssessmentAttempt) -> AssessmentAttempt:
    """Finalize an assessment attempt, score answers, and update assignment status."""
    if attempt.status in ("submitted", "graded"):
        return attempt

    attempt.submitted_at = utc_now()
    attempt = score_attempt(attempt)

    if attempt.assignment:
        attempt.assignment.status = "completed"

    create_notification(
        user_id=attempt.candidate_id,
        title=f"Assessment Submitted: {attempt.assessment.title}",
        message=f"Recorded score: {attempt.total_score}/{attempt.max_score} ({attempt.percentage}%).",
        category="assessment",
        link_url=f"/attempts/{attempt.id}/result",
    )
    if attempt.assessment.created_by and attempt.assessment.created_by != attempt.candidate_id:
        create_notification(
            user_id=attempt.assessment.created_by,
            title=f"New Attempt: {attempt.assessment.title}",
            message=f"{attempt.candidate.full_name} completed an attempt ({attempt.percentage}%).",
            category="evaluation",
            link_url=f"/evaluations/review-attempt/{attempt.id}",
        )

    log_activity(
        attempt.candidate_id,
        "submitted_assessment",
        "assessment_attempt",
        attempt.id,
        f"Score {attempt.percentage}%",
    )
    db.session.commit()
    return attempt
