"""Rubric-driven evaluation workflow coordinating grading, verification, and feedback."""

from extensions import db
from app.models.assessment_attempt import AssessmentAttempt
from app.models.evaluation import Evaluation
from app.models.evaluation_criteria import EvaluationCriteria
from app.models.feedback import Feedback
from app.models.project_submission import ProjectSubmission
from app.services.certificate_service import issue_certificate
from app.services.notification_service import create_notification, log_activity
from app.services.scoring_service import grade_descriptive_answers
from app.services.verification_service import verify_candidate_skill
from app.utils.scoring_helpers import calculate_percentage
from app.utils.validators import validate_score_bounds


def evaluate_project_submission(
    submission: ProjectSubmission,
    evaluator_id: int,
    criteria_inputs: list[dict],
    decision: str,
    summary_comments: str,
    strengths: str = "",
    improvements: str = "",
    verify_skill_flag: bool = True,
    verification_level: str = "auto",
    badge_note: str = "",
) -> Evaluation:
    """Create a rubric-based Evaluation, update submission status, and optionally verify skill."""
    total_awarded = 0.0
    total_max = 0.0

    evaluation = Evaluation(
        submission_id=submission.id,
        evaluator_id=evaluator_id,
        candidate_id=submission.candidate_id,
        decision=decision,
        summary_comments=summary_comments.strip(),
        strengths=strengths.strip(),
        improvements=improvements.strip(),
    )
    db.session.add(evaluation)
    db.session.flush()

    for idx, item in enumerate(criteria_inputs, start=1):
        max_m = float(item.get("max_marks", 20))
        awarded_m = validate_score_bounds(item.get("awarded_marks", 0), max_m)
        total_max += max_m
        total_awarded += awarded_m
        db.session.add(
            EvaluationCriteria(
                evaluation_id=evaluation.id,
                criterion_name=item.get("name", f"Criterion {idx}"),
                max_marks=max_m,
                awarded_marks=awarded_m,
                remarks=item.get("remarks", "").strip(),
                order_index=idx,
            )
        )

    if total_max <= 0:
        total_max = float(submission.task.max_score or 100)

    evaluation.total_score = round(total_awarded, 2)
    evaluation.max_score = round(total_max, 2)
    evaluation.percentage = calculate_percentage(total_awarded, total_max)

    submission.status = decision
    db.session.flush()

    # Automatically post constructive feedback record
    db.session.add(
        Feedback(
            sender_id=evaluator_id,
            recipient_id=submission.candidate_id,
            submission_id=submission.id,
            evaluation_id=evaluation.id,
            category="code_review",
            rating=5 if evaluation.percentage >= 85 else (4 if evaluation.percentage >= 70 else 3),
            subject=f"Evaluation Review: {submission.title}",
            message=summary_comments.strip(),
        )
    )

    create_notification(
        user_id=submission.candidate_id,
        title=f"Project Evaluated: {submission.title}",
        message=f"Decision: {decision.replace('_', ' ').title()} · Score {evaluation.percentage}%.",
        category="evaluation",
        link_url=f"/evaluations/{evaluation.id}",
    )

    if decision == "approved" and verify_skill_flag and submission.task:
        verification = verify_candidate_skill(
            candidate_id=submission.candidate_id,
            skill_id=submission.task.skill_id,
            evaluator_id=evaluator_id,
            score_achieved=evaluation.percentage,
            organization_id=submission.task.organization_id,
            evaluation_id=evaluation.id,
            level_override=verification_level,
            notes=badge_note or f"Verified via practical task '{submission.task.title}'",
        )
        issue_certificate(verification, generate_pdf=True)

    log_activity(
        evaluator_id,
        "evaluated_submission",
        "evaluation",
        evaluation.id,
        f"Evaluated '{submission.title}' -> {decision} ({evaluation.percentage}%)",
    )
    db.session.commit()
    return evaluation


def evaluate_assessment_attempt(
    attempt: AssessmentAttempt,
    evaluator_id: int,
    marks_map: dict,
    notes_map: dict,
    decision: str,
    summary_comments: str,
    verify_skill_flag: bool = False,
) -> Evaluation:
    """Grade descriptive answers in an attempt and record a formal evaluation."""
    attempt = grade_descriptive_answers(attempt, marks_map, notes_map)

    evaluation = Evaluation(
        attempt_id=attempt.id,
        evaluator_id=evaluator_id,
        candidate_id=attempt.candidate_id,
        total_score=attempt.total_score,
        max_score=attempt.max_score,
        percentage=attempt.percentage,
        decision=decision,
        summary_comments=summary_comments.strip(),
    )
    db.session.add(evaluation)
    db.session.flush()

    if decision == "approved" and verify_skill_flag and attempt.assessment:
        verification = verify_candidate_skill(
            candidate_id=attempt.candidate_id,
            skill_id=attempt.assessment.skill_id,
            evaluator_id=evaluator_id,
            score_achieved=attempt.percentage,
            organization_id=attempt.assessment.organization_id,
            assessment_attempt_id=attempt.id,
            evaluation_id=evaluation.id,
            notes=f"Verified via assessment '{attempt.assessment.title}'",
        )
        issue_certificate(verification, generate_pdf=True)

    create_notification(
        user_id=attempt.candidate_id,
        title=f"Assessment Graded: {attempt.assessment.title}",
        message=f"Final score: {attempt.percentage}%.",
        category="evaluation",
        link_url=f"/attempts/{attempt.id}/result",
    )
    log_activity(
        evaluator_id,
        "graded_attempt",
        "assessment_attempt",
        attempt.id,
        f"Final score {attempt.percentage}%",
    )
    db.session.commit()
    return evaluation



def get_evaluation_backlog_counts() -> dict:
    """Return pending practical submissions and descriptive attempts awaiting grading."""
    subs = ProjectSubmission.query.filter(
        ProjectSubmission.status.in_(["submitted", "under_review", "needs_improvement"])
    ).count()
    attempts = AssessmentAttempt.query.filter_by(status="submitted").count()
    return {"pending_submissions": subs, "pending_attempts": attempts, "total_queue": subs + attempts}



def get_decision_distribution() -> dict[str, int]:
    """Return counts of recorded evaluations grouped by rubric decision."""
    counts = {"approved": 0, "needs_improvement": 0, "rejected": 0}
    for row in Evaluation.query.all():
        key = row.decision or "needs_improvement"
        counts[key] = counts.get(key, 0) + 1
    return counts



def _mean_rounded(values: list[float]) -> float:
    """Compute 1-decimal arithmetic mean or 0.0 for empty sequences."""
    return round(sum(values) / len(values), 1) if values else 0.0


def get_evaluator_average_score(evaluator_id: int) -> float:
    """Compute average percentage score awarded by a given evaluator."""
    rows = Evaluation.query.filter_by(evaluator_id=evaluator_id).all()
    if not rows:
        return 0.0
    scores = [float(ev.percentage or 0.0) for ev in rows]
    return _mean_rounded(scores)
