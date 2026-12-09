"""Candidate directory, search, and candidate assessment history routes."""

from flask import Blueprint, abort, jsonify, render_template, request
from flask_login import current_user, login_required
from extensions import db
from app.models.skill import Skill
from app.models.user import User
from app.services.candidate_service import (
    compute_candidate_readiness_score,
    get_candidate_summary,
    get_verified_skill_ratio,
    search_candidates,
)
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.permissions import can_view_candidate_report

candidate_bp = Blueprint("candidates", __name__, url_prefix="/candidates")


@candidate_bp.route("/")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def candidate_list():
    candidates = User.query.filter_by(role="candidate", is_active=True).order_by(User.full_name.asc()).all()
    return render_template("candidates/candidate_list.html", candidates=candidates)


@candidate_bp.route("/search")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def candidate_search():
    q = request.args.get("q", "").strip()
    skill_id = request.args.get("skill_id", type=int)
    verified_only = request.args.get("verified_only") == "1"
    candidates = search_candidates(q, skill_id, verified_only)
    skills = Skill.query.filter_by(is_active=True).order_by(Skill.name.asc()).all()
    return render_template(
        "candidates/candidate_search.html",
        candidates=candidates,
        skills=skills,
        q=q,
        active_skill_id=skill_id,
        verified_only=verified_only,
    )


@candidate_bp.route("/<int:candidate_id>")
@login_required
def candidate_details(candidate_id: int):
    if not can_view_candidate_report(current_user, candidate_id):
        abort(403)
    summary = get_candidate_summary(candidate_id)
    if not summary["candidate"] or summary["candidate"].role != "candidate":
        abort(404)
    return render_template("candidates/candidate_details.html", summary=summary)


@candidate_bp.route("/<int:candidate_id>/assessments")
@login_required
def candidate_assessments(candidate_id: int):
    if not can_view_candidate_report(current_user, candidate_id):
        abort(403)
    summary = get_candidate_summary(candidate_id)
    if not summary["candidate"]:
        abort(404)
    return render_template("candidates/candidate_assessments.html", summary=summary)



@candidate_bp.route("/api/list")
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def api_candidate_list():
    q = request.args.get("q", "").strip()
    verified_only = request.args.get("verified_only") == "1"
    rows = search_candidates(q, None, verified_only)
    return jsonify(
        {
            "count": len(rows),
            "candidates": [
                {"id": u.id, "full_name": u.full_name, "username": u.username}
                for u in rows
            ],
        }
    )



@candidate_bp.route("/api/readiness")
@login_required
def my_readiness_api():
    """Return portfolio readiness index and verified-skill ratio for the signed-in user."""
    readiness = compute_candidate_readiness_score(current_user.id)
    readiness["skill_coverage"] = get_verified_skill_ratio(current_user.id)
    readiness["role"] = current_user.role
    return jsonify(readiness)
