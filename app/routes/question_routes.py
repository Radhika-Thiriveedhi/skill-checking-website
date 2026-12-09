"""Question bank management routes scoped to an assessment."""

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user
from extensions import db
from app.forms.question_forms import QuestionForm
from app.models.assessment import Assessment
from app.models.assessment_question import AssessmentQuestion
from app.services.question_service import (
    add_question_to_assessment,
    delete_question,
    update_question,
)
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.permissions import can_edit_assessment
from app.utils.route_helpers import extract_question_payload

question_bp = Blueprint("questions", __name__, url_prefix="/assessments/<int:assessment_id>/questions")


def _load_editable_assessment(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    if not can_edit_assessment(current_user, assessment):
        abort(403)
    return assessment


def _load_editable_question(assessment_id: int, question_id: int):
    assessment = _load_editable_assessment(assessment_id)
    question = AssessmentQuestion.query.filter_by(id=question_id, assessment_id=assessment.id).first()
    if not question:
        abort(404)
    return assessment, question


@question_bp.route("/")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def question_list(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    return render_template("assessments/question_list.html", assessment=assessment)


@question_bp.route("/add", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def add_question(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    if not can_edit_assessment(current_user, assessment):
        abort(403)

    form = QuestionForm()
    if form.validate_on_submit():
        add_question_to_assessment(assessment, extract_question_payload(form))
        flash("Question added to assessment.", "success")
        return redirect(url_for("questions.question_list", assessment_id=assessment.id))
    return render_template("assessments/add_question.html", form=form, assessment=assessment)


@question_bp.route("/<int:question_id>/edit", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def edit_question(assessment_id: int, question_id: int):
    assessment, question = _load_editable_question(assessment_id, question_id)

    form = QuestionForm(obj=question)
    if not form.is_submitted():
        form.section_title.data = question.section.title if question.section else ""
        opt_map = {o.option_label: o for o in question.options}
        form.option_a.data = opt_map["A"].option_text if "A" in opt_map else ""
        form.option_b.data = opt_map["B"].option_text if "B" in opt_map else ""
        form.option_c.data = opt_map["C"].option_text if "C" in opt_map else ""
        form.option_d.data = opt_map["D"].option_text if "D" in opt_map else ""
        if question.correct_option:
            form.correct_option.data = question.correct_option.option_label

    if form.validate_on_submit():
        update_question(question, extract_question_payload(form))
        flash("Question updated.", "success")
        return redirect(url_for("questions.question_list", assessment_id=assessment.id))
    return render_template(
        "assessments/edit_question.html", form=form, assessment=assessment, question=question
    )


@question_bp.route("/<int:question_id>/delete", methods=["POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def remove_question(assessment_id: int, question_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    question = db.session.get(AssessmentQuestion, question_id)
    if not assessment or not question or question.assessment_id != assessment.id:
        abort(404)
    if not can_edit_assessment(current_user, assessment):
        abort(403)
    delete_question(question)
    flash("Question deleted.", "info")
    return redirect(url_for("questions.question_list", assessment_id=assessment.id))
