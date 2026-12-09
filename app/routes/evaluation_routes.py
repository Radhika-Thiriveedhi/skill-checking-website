"""Evaluator review queue, rubric grading, and evaluation history routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.evaluation_forms import EvaluationForm
from app.models.assessment_attempt import AssessmentAttempt
from app.models.evaluation import Evaluation
from app.models.project_submission import ProjectSubmission
from app.services.evaluation_service import (
    evaluate_assessment_attempt,
    evaluate_project_submission,
    get_decision_distribution,
    get_evaluator_average_score,
)
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN, RUBRIC_PRESETS
from app.utils.decorators import role_required
from app.utils.permissions import can_review_submission

evaluation_bp = Blueprint("evaluations", __name__, url_prefix="/evaluations")


@evaluation_bp.route("/queue")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def evaluation_queue():
    pending_submissions = ProjectSubmission.query.filter(
        ProjectSubmission.status.in_(["submitted", "under_review", "needs_improvement"])
    ).order_by(ProjectSubmission.submitted_at.asc()).all()
    pending_attempts = AssessmentAttempt.query.filter_by(status="submitted").order_by(
        AssessmentAttempt.submitted_at.asc()
    ).all()
    return render_template(
        "evaluations/evaluation_queue.html",
        pending_submissions=pending_submissions,
        pending_attempts=pending_attempts,
    )


@evaluation_bp.route("/review/<int:submission_id>", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def review_submission(submission_id: int):
    submission = db.session.get(ProjectSubmission, submission_id)
    if not submission:
        abort(404)
    if not can_review_submission(current_user, submission):
        abort(403)

    rubric = submission.task.rubric_items if submission.task else RUBRIC_PRESETS["default"]
    form = EvaluationForm()

    if form.validate_on_submit():
        criteria_inputs = []
        for idx, item in enumerate(rubric, start=1):
            awarded = request.form.get(f"criterion_score_{idx}", type=float)
            if awarded is None:
                awarded = float(item["max_marks"]) * 0.8
            remark = request.form.get(f"criterion_remark_{idx}", "")
            criteria_inputs.append(
                {
                    "name": item["name"],
                    "max_marks": item["max_marks"],
                    "awarded_marks": awarded,
                    "remarks": remark,
                }
            )

        evaluation = evaluate_project_submission(
            submission=submission,
            evaluator_id=current_user.id,
            criteria_inputs=criteria_inputs,
            decision=form.decision.data,
            summary_comments=form.summary_comments.data,
            strengths=form.strengths.data or "",
            improvements=form.improvements.data or "",
            verify_skill_flag=bool(form.verify_skill.data),
            verification_level=form.verification_level.data,
            badge_note=form.badge_note.data or "",
        )
        flash("Evaluation recorded and candidate notified.", "success")
        return redirect(url_for("evaluations.evaluation_details", evaluation_id=evaluation.id))

    return render_template(
        "evaluations/review_submission.html",
        submission=submission,
        rubric=rubric,
        form=form,
    )


@evaluation_bp.route("/review-attempt/<int:attempt_id>", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def review_attempt(attempt_id: int):
    attempt = db.session.get(AssessmentAttempt, attempt_id)
    if not attempt:
        abort(404)
    form = EvaluationForm()

    if form.validate_on_submit():
        marks_map = {}
        notes_map = {}
        for ans in attempt.answers:
            if ans.question and ans.question.question_type != "mcq":
                marks_map[str(ans.question_id)] = request.form.get(f"q_marks_{ans.question_id}", 0, type=float)
                notes_map[str(ans.question_id)] = request.form.get(f"q_note_{ans.question_id}", "")

        evaluation = evaluate_assessment_attempt(
            attempt=attempt,
            evaluator_id=current_user.id,
            marks_map=marks_map,
            notes_map=notes_map,
            decision=form.decision.data,
            summary_comments=form.summary_comments.data,
            verify_skill_flag=bool(form.verify_skill.data),
        )
        flash("Assessment descriptive answers graded!", "success")
        return redirect(url_for("evaluations.evaluation_details", evaluation_id=evaluation.id))

    return render_template("evaluations/review_submission.html", attempt=attempt, submission=None, rubric=[], form=form)


@evaluation_bp.route("/<int:evaluation_id>")
@login_required
def evaluation_details(evaluation_id: int):
    evaluation = db.session.get(Evaluation, evaluation_id)
    if not evaluation:
        abort(404)
    if current_user.role == "candidate" and evaluation.candidate_id != current_user.id:
        abort(403)
    return render_template("evaluations/evaluation_details.html", evaluation=evaluation)


@evaluation_bp.route("/rubric")
@login_required
def evaluation_rubric():
    return render_template("evaluations/evaluation_rubric.html", presets=RUBRIC_PRESETS)


@evaluation_bp.route("/history")
@login_required
def evaluation_history():
    if current_user.role == "candidate":
        evaluations = Evaluation.query.filter_by(candidate_id=current_user.id).order_by(
            Evaluation.evaluated_at.desc()
        ).all()
    else:
        evaluations = Evaluation.query.order_by(Evaluation.evaluated_at.desc()).all()
    return render_template("evaluations/evaluation_history.html", evaluations=evaluations)



@evaluation_bp.route("/api/rubric-presets")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def rubric_presets_api():
    """Expose standardized skill rubric templates as JSON for evaluator tools."""
    return jsonify({"count": len(RUBRIC_PRESETS), "domains": sorted(RUBRIC_PRESETS.keys()), "presets": RUBRIC_PRESETS})



@evaluation_bp.route("/api/summary")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def evaluation_summary_api():
    """Return evaluator-scoped rubric decision totals and personal mean score."""
    dist = get_decision_distribution()
    return jsonify(
        {
            "total": sum(dist.values()),
            "decisions": dist,
            "my_average_percentage": get_evaluator_average_score(current_user.id),
        }
    )
