"""Role-specific workspace dashboard routes."""

from flask import Blueprint, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from app.models.activity_log import ActivityLog
from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.certificate import Certificate
from app.models.evaluation import Evaluation
from app.models.organization import Organization
from app.models.practical_task import PracticalTask
from app.models.project_submission import ProjectSubmission
from app.models.skill_verification import SkillVerification
from app.models.user import User
from app.services.candidate_service import get_candidate_summary
from app.utils.constants import ROLE_CANDIDATE, ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    """Route authenticated users directly to their role workspace."""
    if current_user.role == ROLE_CANDIDATE:
        return redirect(url_for("dashboard.candidate_dashboard"))
    if current_user.role == ROLE_EVALUATOR:
        return redirect(url_for("dashboard.evaluator_dashboard"))
    if current_user.role == ROLE_ORG_ADMIN:
        return redirect(url_for("dashboard.organization_dashboard"))
    if current_user.role == ROLE_SUPER_ADMIN:
        return redirect(url_for("dashboard.admin_dashboard"))
    return redirect(url_for("home.index"))


@dashboard_bp.route("/candidate")
@role_required(ROLE_CANDIDATE)
def candidate_dashboard():
    summary = get_candidate_summary(current_user.id)
    open_tasks = PracticalTask.query.filter_by(is_active=True).order_by(PracticalTask.created_at.desc()).limit(4).all()
    available_assessments = Assessment.query.filter_by(is_published=True).order_by(Assessment.created_at.desc()).limit(4).all()
    return render_template(
        "dashboard/candidate_dashboard.html",
        summary=summary,
        open_tasks=open_tasks,
        available_assessments=available_assessments,
    )


@dashboard_bp.route("/evaluator")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def evaluator_dashboard():
    pending_submissions = (
        ProjectSubmission.query.filter(ProjectSubmission.status.in_(["submitted", "under_review"]))
        .order_by(ProjectSubmission.submitted_at.asc())
        .limit(8)
        .all()
    )
    pending_attempts = (
        AssessmentAttempt.query.filter_by(status="submitted")
        .order_by(AssessmentAttempt.submitted_at.asc())
        .limit(6)
        .all()
    )
    my_assessments = Assessment.query.order_by(Assessment.created_at.desc()).limit(6).all()
    recent_evaluations = (
        Evaluation.query.order_by(Evaluation.evaluated_at.desc()).limit(6).all()
    )
    stats = {
        "queue_count": ProjectSubmission.query.filter(
            ProjectSubmission.status.in_(["submitted", "under_review"])
        ).count(),
        "assessments_count": Assessment.query.count(),
        "evaluations_done": Evaluation.query.filter_by(evaluator_id=current_user.id).count(),
        "verifications_issued": SkillVerification.query.filter_by(
            evaluator_id=current_user.id, status="verified"
        ).count(),
    }
    return render_template(
        "dashboard/evaluator_dashboard.html",
        pending_submissions=pending_submissions,
        pending_attempts=pending_attempts,
        my_assessments=my_assessments,
        recent_evaluations=recent_evaluations,
        stats=stats,
    )


@dashboard_bp.route("/organization")
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def organization_dashboard():
    org = current_user.primary_organization() or Organization.query.first()
    candidates = User.query.filter_by(role="candidate", is_active=True).limit(8).all()
    recent_verifications = (
        SkillVerification.query.filter_by(status="verified")
        .order_by(SkillVerification.verified_at.desc())
        .limit(8)
        .all()
    )
    assessments = Assessment.query.order_by(Assessment.created_at.desc()).limit(6).all()
    stats = {
        "candidates": User.query.filter_by(role="candidate").count(),
        "evaluators": User.query.filter_by(role="evaluator").count(),
        "assessments": Assessment.query.count(),
        "verifications": SkillVerification.query.filter_by(status="verified").count(),
        "assignments": AssessmentAssignment.query.count(),
    }
    return render_template(
        "dashboard/organization_dashboard.html",
        organization=org,
        candidates=candidates,
        recent_verifications=recent_verifications,
        assessments=assessments,
        stats=stats,
    )


@dashboard_bp.route("/admin")
@role_required(ROLE_SUPER_ADMIN)
def admin_dashboard():
    stats = {
        "users": User.query.count(),
        "organizations": Organization.query.count(),
        "assessments": Assessment.query.count(),
        "submissions": ProjectSubmission.query.count(),
        "verifications": SkillVerification.query.filter_by(status="verified").count(),
        "certificates": Certificate.query.filter_by(is_valid=True).count(),
    }
    recent_logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(10).all()
    organizations = Organization.query.order_by(Organization.created_at.desc()).limit(6).all()
    return render_template(
        "dashboard/admin_dashboard.html",
        stats=stats,
        recent_logs=recent_logs,
        organizations=organizations,
    )



@dashboard_bp.route("/api/summary")
@login_required
def dashboard_summary_api():
    """Return high-level role-appropriate counts for the current dashboard session."""
    return jsonify(
        {
            "role": current_user.role,
            "username": current_user.username,
            "assessments": Assessment.query.filter_by(is_published=True).count(),
            "tasks": PracticalTask.query.filter_by(is_active=True).count(),
            "organizations": Organization.query.filter_by(is_verified=True).count(),
            "certificates_total": Certificate.query.filter_by(is_valid=True).count(),
        }
    )
