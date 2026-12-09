"""Assessment assignment routes for evaluators and organization admins."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.assignment_forms import AssignmentForm
from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.models.organization import Organization
from app.models.user import User
from app.services.assignment_service import assign_assessment_to_candidate
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required

assignment_bp = Blueprint("assignments", __name__, url_prefix="/assignments")


@assignment_bp.route("/")
@login_required
def assignment_list():
    if current_user.role == "candidate":
        assignments = AssessmentAssignment.query.filter_by(candidate_id=current_user.id).order_by(
            AssessmentAssignment.assigned_at.desc()
        ).all()
    else:
        assignments = AssessmentAssignment.query.order_by(
            AssessmentAssignment.assigned_at.desc()
        ).all()
    return render_template("assignments/assignment_list.html", assignments=assignments)


@assignment_bp.route("/assign", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def assign_assessment():
    form = AssignmentForm()
    assessments = Assessment.query.filter_by(is_published=True).order_by(Assessment.title.asc()).all()
    candidates = User.query.filter_by(role="candidate", is_active=True).order_by(User.full_name.asc()).all()
    orgs = Organization.query.filter_by(is_active=True).order_by(Organization.name.asc()).all()

    form.assessment_id.choices = [(a.id, f"{a.title} ({a.skill.name})") for a in assessments]
    form.candidate_id.choices = [(c.id, f"{c.full_name} ({c.email})") for c in candidates]
    form.organization_id.choices = [(0, "Default / Assessment Org")] + [(o.id, o.name) for o in orgs]

    if not form.is_submitted():
        if request.args.get("candidate_id", type=int):
            form.candidate_id.data = request.args.get("candidate_id", type=int)
        if request.args.get("assessment_id", type=int):
            form.assessment_id.data = request.args.get("assessment_id", type=int)

    if form.validate_on_submit():
        assignment = assign_assessment_to_candidate(
            assessment_id=form.assessment_id.data,
            candidate_id=form.candidate_id.data,
            assigned_by=current_user.id,
            organization_id=form.organization_id.data,
            due_date_str=form.due_date.data or "",
            max_attempts=form.max_attempts.data,
            notes=form.notes.data or "",
        )
        flash("Assessment assigned to candidate and notification sent.", "success")
        return redirect(url_for("assignments.assignment_details", assignment_id=assignment.id))
    return render_template("assignments/assign_assessment.html", form=form)


@assignment_bp.route("/<int:assignment_id>")
@login_required
def assignment_details(assignment_id: int):
    assignment = db.session.get(AssessmentAssignment, assignment_id)
    if not assignment:
        abort(404)
    if current_user.role == "candidate" and assignment.candidate_id != current_user.id:
        abort(403)
    return render_template("assignments/assignment_details.html", assignment=assignment)



@assignment_bp.route("/api/summary")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def assignment_summary_api():
    """Return role-restricted assessment assignment counts broken down by status."""
    rows = AssessmentAssignment.query.all()
    counts = {}
    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
    return jsonify({"total": len(rows), "by_status": counts})
