"""Assessment listing, creation, editing, and preview routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.assessment_forms import AssessmentForm
from app.models.assessment import Assessment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.organization import Organization
from app.models.skill import Skill
from app.services.assessment_service import create_assessment, update_assessment
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.permissions import can_edit_assessment
from app.utils.route_helpers import extract_assessment_payload

assessment_bp = Blueprint("assessments", __name__, url_prefix="/assessments")


def _populate_assessment_choices(form: AssessmentForm):
    skills = Skill.query.filter_by(is_active=True).order_by(Skill.name.asc()).all()
    orgs = Organization.query.filter_by(is_active=True).order_by(Organization.name.asc()).all()
    form.skill_id.choices = [(s.id, s.name) for s in skills]
    form.organization_id.choices = [(0, "Platform-Wide / Independent")] + [(o.id, o.name) for o in orgs]


@assessment_bp.route("/")
@login_required
def assessment_list():
    skill_id = request.args.get("skill_id", type=int)
    query = Assessment.query
    if current_user.role == "candidate":
        query = query.filter_by(is_published=True)
    if skill_id:
        query = query.filter_by(skill_id=skill_id)
    assessments = query.order_by(Assessment.created_at.desc()).all()
    skills = Skill.query.filter_by(is_active=True).order_by(Skill.name.asc()).all()
    return render_template(
        "assessments/assessment_list.html",
        assessments=assessments,
        skills=skills,
        active_skill_id=skill_id,
    )


@assessment_bp.route("/create", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def create():
    form = AssessmentForm()
    _populate_assessment_choices(form)

    if form.validate_on_submit():
        assessment = create_assessment(extract_assessment_payload(form), creator_id=current_user.id)
        flash(f"Assessment '{assessment.title}' created. Add questions next!", "success")
        return redirect(url_for("questions.question_list", assessment_id=assessment.id))
    return render_template("assessments/create_assessment.html", form=form)


@assessment_bp.route("/<int:assessment_id>")
@login_required
def assessment_details(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    can_edit = can_edit_assessment(current_user, assessment)
    return render_template(
        "assessments/assessment_details.html",
        assessment=assessment,
        can_edit=can_edit,
    )


@assessment_bp.route("/<int:assessment_id>/edit", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def edit(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    if not can_edit_assessment(current_user, assessment):
        abort(403)

    form = AssessmentForm(obj=assessment)
    _populate_assessment_choices(form)
    if not form.is_submitted():
        form.organization_id.data = assessment.organization_id or 0

    if form.validate_on_submit():
        update_assessment(assessment, extract_assessment_payload(form), actor_id=current_user.id)
        flash("Assessment updated.", "success")
        return redirect(url_for("assessments.assessment_details", assessment_id=assessment.id))
    return render_template("assessments/edit_assessment.html", form=form, assessment=assessment)


@assessment_bp.route("/<int:assessment_id>/preview")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def preview(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    return render_template("assessments/assessment_preview.html", assessment=assessment)


@assessment_bp.route("/<int:assessment_id>/toggle-publish", methods=["POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def toggle_publish(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    if not can_edit_assessment(current_user, assessment):
        abort(403)
    assessment.is_published = not assessment.is_published
    db.session.commit()
    state = "published" if assessment.is_published else "moved to draft"
    flash(f"Assessment {state}.", "info")
    return redirect(url_for("assessments.assessment_details", assessment_id=assessment.id))



@assessment_bp.route("/api/list")
@login_required
def api_assessment_list():
    query = Assessment.query
    if current_user.role == "candidate":
        query = query.filter_by(is_published=True)
    items = query.order_by(Assessment.created_at.desc()).all()
    return jsonify(
        {
            "count": len(items),
            "assessments": [
                {
                    "id": a.id,
                    "title": a.title,
                    "slug": a.slug,
                    "difficulty": a.difficulty,
                    "duration_minutes": a.duration_minutes,
                    "is_published": a.is_published,
                }
                for a in items
            ],
        }
    )



@assessment_bp.route("/<int:assessment_id>/api/stats")
@login_required
def assessment_stats_api(assessment_id: int):
    """Return completion and pass-rate metrics for a published or owned assessment."""
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    attempts = AssessmentAttempt.query.filter_by(assessment_id=assessment.id).all()
    completed = [a for a in attempts if a.status in ("submitted", "graded")]
    passed = [a for a in completed if a.passed]
    pass_rate = round((len(passed) / len(completed)) * 100.0, 1) if completed else 0.0
    return jsonify(
        {
            "assessment_id": assessment.id,
            "attempts_total": len(attempts),
            "completed": len(completed),
            "passed": len(passed),
            "pass_rate": pass_rate,
            "question_count": assessment.question_count,
        }
    )
