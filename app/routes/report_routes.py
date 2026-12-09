"""Analytics, candidate/assessment reports, Chart.js API, and PDF export routes."""

from flask import Blueprint, abort, current_app, jsonify, render_template, request, send_file
from flask_login import current_user, login_required
from extensions import db
from app.models.assessment import Assessment
from app.models.organization import Organization
from app.models.user import User
from app.services.report_service import (
    build_assessment_report,
    export_skill_analysis_csv,
    build_candidate_report,
    build_organization_report,
    build_skill_analysis,
    export_assessment_report_pdf,
    export_candidate_report_pdf,
)
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.permissions import can_view_candidate_report

report_bp = Blueprint("reports", __name__, url_prefix="/reports")


@report_bp.route("/")
@login_required
def report_dashboard():
    skill_rows = build_skill_analysis()
    candidates = User.query.filter_by(role="candidate").order_by(User.full_name.asc()).all()
    assessments = Assessment.query.order_by(Assessment.title.asc()).all()
    return render_template(
        "reports/report_dashboard.html",
        skill_rows=skill_rows,
        candidates=candidates,
        assessments=assessments,
    )


@report_bp.route("/candidate")
@report_bp.route("/candidate/<int:candidate_id>")
@login_required
def candidate_performance(candidate_id: int | None = None):
    if candidate_id is None:
        if current_user.role == "candidate":
            candidate_id = current_user.id
        else:
            first_cand = User.query.filter_by(role="candidate").first()
            if not first_cand:
                abort(404)
            candidate_id = first_cand.id

    if not can_view_candidate_report(current_user, candidate_id):
        abort(403)
    report = build_candidate_report(candidate_id)
    if not report["candidate"]:
        abort(404)
    all_candidates = (
        User.query.filter_by(role="candidate").order_by(User.full_name.asc()).all()
        if current_user.role != "candidate"
        else [current_user]
    )
    return render_template("reports/candidate_performance.html", report=report, all_candidates=all_candidates)


@report_bp.route("/assessment")
@report_bp.route("/assessment/<int:assessment_id>")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def assessment_performance(assessment_id: int | None = None):
    assessments = Assessment.query.order_by(Assessment.title.asc()).all()
    target_id = assessment_id or (assessments[0].id if assessments else None)
    report = build_assessment_report(target_id) if target_id else None
    return render_template(
        "reports/assessment_performance.html",
        report=report,
        assessments=assessments,
    )


@report_bp.route("/skills")
@login_required
def skill_analysis():
    skill_rows = build_skill_analysis()
    return render_template("reports/skill_analysis.html", skill_rows=skill_rows)


@report_bp.route("/organization")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def organization_report():
    org_id = request.args.get("org_id", type=int)
    report = build_organization_report(org_id)
    return render_template("reports/organization_report.html", report=report)


@report_bp.route("/export/candidate/<int:candidate_id>")
@login_required
def export_candidate_pdf(candidate_id: int):
    if not can_view_candidate_report(current_user, candidate_id):
        abort(403)
    candidate = db.session.get(User, candidate_id)
    if not candidate:
        abort(404)
    pdf_path = export_candidate_report_pdf(candidate_id)
    return send_file(pdf_path, as_attachment=True, download_name=f"skillproof_{candidate.username}_report.pdf")


@report_bp.route("/export/assessment/<int:assessment_id>")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def export_assessment_pdf(assessment_id: int):
    assessment = db.session.get(Assessment, assessment_id)
    if not assessment:
        abort(404)
    pdf_path = export_assessment_report_pdf(assessment_id)
    return send_file(pdf_path, as_attachment=True, download_name=f"skillproof_{assessment.slug}_report.pdf")


@report_bp.route("/api/charts")
@login_required
def charts_api():
    """Return live JSON datasets for Chart.js visualizations."""
    skill_rows = build_skill_analysis()
    return jsonify(
        {
            "skills": [r["skill"].name for r in skill_rows],
            "verified_counts": [r["verified_count"] for r in skill_rows],
            "avg_scores": [r["avg_score"] for r in skill_rows],
        }
    )



@report_bp.route("/export/skill-analysis.csv")
@login_required
def export_skill_csv():
    """Download formula-sanitized skill verification analytics as CSV."""
    if current_user.role not in ("evaluator", "org_admin", "super_admin"):
        abort(403)
    export_dir = current_app.config.get("REPORT_FOLDER") or current_app.config["UPLOAD_FOLDER"]
    csv_path = export_skill_analysis_csv(export_dir)
    return send_file(csv_path, mimetype="text/csv", as_attachment=True, download_name="skillproof_skill_analysis.csv")
