"""Super Admin & Org Admin governance routes for users, orgs, submissions, and logs."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from extensions import db
from app.models.activity_log import ActivityLog
from app.models.assessment import Assessment
from app.models.organization import Organization
from app.models.project_submission import ProjectSubmission
from app.models.skill_verification import SkillVerification
from app.models.user import User
from app.services.notification_service import log_activity
from app.utils.constants import ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN, VALID_ROLES
from app.utils.decorators import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def users():
    role_filter = request.args.get("role", "").strip()
    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    user_list = query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=user_list, role_filter=role_filter, valid_roles=VALID_ROLES)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@role_required(ROLE_SUPER_ADMIN)
def toggle_user(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    if user.id == current_user.id:
        flash("You cannot deactivate your own active admin account.", "warning")
        return redirect(url_for("admin.users"))
    user.is_active = not user.is_active
    log_activity(current_user.id, "toggled_user_status", "user", user.id, f"active={user.is_active}")
    db.session.commit()
    flash(f"Updated status for {user.full_name}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@role_required(ROLE_SUPER_ADMIN)
def change_role(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    new_role = request.form.get("role", "").strip()
    if new_role not in VALID_ROLES:
        flash("Invalid role specified.", "danger")
        return redirect(url_for("admin.users"))
    user.role = new_role
    log_activity(current_user.id, "changed_user_role", "user", user.id, f"role={new_role}")
    db.session.commit()
    flash(f"Role for {user.full_name} updated to {user.role_label}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/organizations")
@role_required(ROLE_SUPER_ADMIN, ROLE_ORG_ADMIN)
def organizations():
    orgs = Organization.query.order_by(Organization.created_at.desc()).all()
    return render_template("admin/organizations.html", organizations=orgs)


@admin_bp.route("/organizations/<int:org_id>/verify", methods=["POST"])
@role_required(ROLE_SUPER_ADMIN)
def verify_organization(org_id: int):
    org = db.session.get(Organization, org_id)
    if not org:
        abort(404)
    org.is_verified = not org.is_verified
    log_activity(current_user.id, "toggled_org_verified", "organization", org.id, f"verified={org.is_verified}")
    db.session.commit()
    flash(f"Organization '{org.name}' verification updated.", "success")
    return redirect(url_for("admin.organizations"))


@admin_bp.route("/assessments")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def assessments():
    items = Assessment.query.order_by(Assessment.created_at.desc()).all()
    return render_template("admin/assessments.html", assessments=items)


@admin_bp.route("/submissions")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def submissions():
    items = ProjectSubmission.query.order_by(ProjectSubmission.submitted_at.desc()).all()
    return render_template("admin/submissions.html", submissions=items)


@admin_bp.route("/verifications")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def verifications():
    items = SkillVerification.query.order_by(SkillVerification.verified_at.desc()).all()
    return render_template("admin/verifications.html", verifications=items)


@admin_bp.route("/activity-logs")
@role_required(ROLE_SUPER_ADMIN, ROLE_ORG_ADMIN)
def activity_logs():
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(150).all()
    return render_template("admin/activity_logs.html", logs=logs)



@admin_bp.route("/api/overview")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def api_admin_overview():
    return jsonify(
        {
            "users": User.query.count(),
            "organizations": Organization.query.count(),
            "assessments": Assessment.query.count(),
            "submissions": ProjectSubmission.query.count(),
            "verified_skills": SkillVerification.query.filter_by(status="verified").count(),
            "pending_submissions": ProjectSubmission.query.filter(
                ProjectSubmission.status.in_(["submitted", "under_review"])
            ).count(),
        }
    )
