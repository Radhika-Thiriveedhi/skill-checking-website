"""Online timed assessment engine routes (start, take question-by-question, save, submit, result)."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.candidate_answer import CandidateAnswer
from app.services.assessment_engine import save_candidate_answer, start_attempt, submit_attempt

attempt_bp = Blueprint("attempts", __name__, url_prefix="/attempts")


@attempt_bp.route("/history")
@login_required
def attempt_history():
    if current_user.role == "candidate":
        attempts = AssessmentAttempt.query.filter_by(candidate_id=current_user.id).order_by(
            AssessmentAttempt.started_at.desc()
        ).all()
    else:
        attempts = AssessmentAttempt.query.order_by(AssessmentAttempt.started_at.desc()).all()
    return render_template("attempts/attempt_history.html", attempts=attempts)


@attempt_bp.route("/start/<int:assessment_id>", methods=["GET", "POST"])
@login_required
def start_assessment(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    if not assessment.is_published and current_user.role == "candidate":
        abort(403)

    prior_attempts = AssessmentAttempt.query.filter_by(
        assessment_id=assessment.id, candidate_id=current_user.id
    ).order_by(AssessmentAttempt.started_at.desc()).all()
    active_attempt = next((a for a in prior_attempts if a.status == "in_progress"), None)

    if request.method == "POST":
        if not assessment.allow_retake and any(a.status != "in_progress" for a in prior_attempts):
            flash("Retakes are disabled for this assessment.", "warning")
            return redirect(url_for("attempts.attempt_history"))
        attempt = start_attempt(assessment, current_user.id)
        return redirect(url_for("attempts.take_assessment", attempt_id=attempt.id, q=1))

    return render_template(
        "attempts/start_assessment.html",
        assessment=assessment,
        prior_attempts=prior_attempts,
        active_attempt=active_attempt,
    )


@attempt_bp.route("/take/<int:attempt_id>", methods=["GET", "POST"])
@login_required
def take_assessment(attempt_id: int):
    attempt = db.session.get(AssessmentAttempt, attempt_id)
    if not attempt:
        abort(404)
    if attempt.candidate_id != current_user.id and current_user.role == "candidate":
        abort(403)
    if attempt.status in ("submitted", "graded"):
        return redirect(url_for("attempts.assessment_result", attempt_id=attempt.id))

    questions = attempt.assessment.questions
    if not questions:
        flash("This assessment does not have any questions yet.", "warning")
        return redirect(url_for("assessments.assessment_details", assessment_id=attempt.assessment_id))

    q_num = request.args.get("q", 1, type=int)
    q_num = max(1, min(q_num, len(questions)))

    if request.method == "POST":
        question_id = request.form.get("question_id", type=int)
        selected_option_id = request.form.get("selected_option_id", type=int)
        answer_text = request.form.get("answer_text", "")
        if question_id:
            save_candidate_answer(attempt, question_id, selected_option_id, answer_text)

        action = request.form.get("nav_action", "next")
        if action == "finish":
            submit_attempt(attempt)
            flash("Assessment submitted and graded!", "success")
            return redirect(url_for("attempts.assessment_result", attempt_id=attempt.id))
        if action == "prev":
            q_num = max(1, q_num - 1)
        elif action == "next":
            q_num = min(len(questions), q_num + 1)
        elif action.startswith("goto:"):
            try:
                q_num = max(1, min(int(action.split(":", 1)[1]), len(questions)))
            except ValueError:
                pass
        return redirect(url_for("attempts.take_assessment", attempt_id=attempt.id, q=q_num))

    if attempt.seconds_remaining == 0 and attempt.expires_at:
        submit_attempt(attempt)
        flash("Time limit reached; your saved answers were automatically submitted.", "info")
        return redirect(url_for("attempts.assessment_result", attempt_id=attempt.id))

    current_question = questions[q_num - 1]
    answers_map = {a.question_id: a for a in attempt.answers}
    current_answer = answers_map.get(current_question.id)

    return render_template(
        "attempts/take_assessment.html",
        attempt=attempt,
        assessment=attempt.assessment,
        questions=questions,
        current_question=current_question,
        current_answer=current_answer,
        answers_map=answers_map,
        q_num=q_num,
        total_questions=len(questions),
    )


@attempt_bp.route("/<int:attempt_id>/save-answer", methods=["POST"])
@login_required
def save_answer_api(attempt_id: int):
    attempt = db.session.get(AssessmentAttempt, attempt_id)
    if not attempt or attempt.candidate_id != current_user.id:
        return jsonify({"ok": False, "error": "Unauthorized"}), 403
    if attempt.status != "in_progress":
        return jsonify({"ok": False, "error": "Attempt already submitted"}), 400

    data = request.get_json(silent=True) or request.form
    question_id = int(data.get("question_id", 0))
    selected_option_id = data.get("selected_option_id")
    answer_text = data.get("answer_text", "")
    if not question_id:
        return jsonify({"ok": False, "error": "Missing question_id"}), 400

    save_candidate_answer(
        attempt,
        question_id=question_id,
        selected_option_id=int(selected_option_id) if selected_option_id else None,
        answer_text=answer_text,
    )
    return jsonify({"ok": True, "saved_count": CandidateAnswer.query.filter_by(attempt_id=attempt.id).count()})


@attempt_bp.route("/<int:attempt_id>/submit", methods=["POST"])
@login_required
def submit_assessment(attempt_id: int):
    attempt = db.session.get(AssessmentAttempt, attempt_id)
    if not attempt:
        abort(404)
    if attempt.candidate_id != current_user.id and current_user.role == "candidate":
        abort(403)
    question_id = request.form.get("question_id", type=int)
    if question_id:
        save_candidate_answer(
            attempt,
            question_id=question_id,
            selected_option_id=request.form.get("selected_option_id", type=int),
            answer_text=request.form.get("answer_text", ""),
        )
    submit_attempt(attempt)
    flash("Assessment completed!", "success")
    return redirect(url_for("attempts.assessment_result", attempt_id=attempt.id))


@attempt_bp.route("/<int:attempt_id>/result")
@login_required
def assessment_result(attempt_id: int):
    attempt = db.session.get(AssessmentAttempt, attempt_id)
    if not attempt:
        abort(404)
    if current_user.role == "candidate" and attempt.candidate_id != current_user.id:
        abort(403)
    answers_map = {a.question_id: a for a in attempt.answers}
    return render_template("attempts/assessment_result.html", attempt=attempt, answers_map=answers_map)



@attempt_bp.route("/api/my-history")
@login_required
def my_attempt_history_api():
    """Return assessment attempt history for the current candidate as JSON."""
    attempts = (
        AssessmentAttempt.query.filter_by(candidate_id=current_user.id)
        .order_by(AssessmentAttempt.started_at.desc())
        .all()
    )
    return jsonify(
        {
            "count": len(attempts),
            "attempts": [
                {
                    "id": a.id,
                    "assessment_id": a.assessment_id,
                    "status": a.status,
                    "percentage": round(float(a.percentage or 0.0), 1),
                    "passed": bool(a.passed),
                    "attempt_number": a.attempt_number,
                }
                for a in attempts
            ],
        }
    )
