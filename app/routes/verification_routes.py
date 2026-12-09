"""Skill verification records, badge details, and verification audit routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.models.skill_verification import SkillVerification
from app.services.verification_service import revoke_verification
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required

verification_bp = Blueprint("verification", __name__, url_prefix="/verification")


@verification_bp.route("/")
@login_required
def verified_skills():
    if current_user.role == "candidate":
        verifications = SkillVerification.query.filter_by(
            candidate_id=current_user.id, status="verified"
        ).order_by(SkillVerification.verified_at.desc()).all()
    else:
        verifications = SkillVerification.query.filter_by(status="verified").order_by(
            SkillVerification.verified_at.desc()
        ).all()
    return render_template("verification/verified_skills.html", verifications=verifications)


@verification_bp.route("/skill/<int:verification_id>")
@login_required
def skill_details(verification_id: int):
    verification = db.session.get(SkillVerification, verification_id)
    if not verification:
        abort(404)
    return render_template("verification/skill_details.html", verification=verification)


@verification_bp.route("/history")
@login_required
def verification_history():
    if current_user.role == "candidate":
        verifications = SkillVerification.query.filter_by(candidate_id=current_user.id).order_by(
            SkillVerification.verified_at.desc()
        ).all()
    else:
        verifications = SkillVerification.query.order_by(SkillVerification.verified_at.desc()).all()
    return render_template("verification/verification_history.html", verifications=verifications)


@verification_bp.route("/<int:verification_id>/revoke", methods=["POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def revoke(verification_id: int):
    reason = request.form.get("reason", "Revoked by administrator")
    if revoke_verification(verification_id, current_user.id, reason):
        flash("Verification record revoked.", "info")
    return redirect(url_for("verification.verification_history"))



@verification_bp.route("/api/list")
@login_required
def api_verification_list():
    query = SkillVerification.query.filter_by(status="verified")
    if current_user.role == "candidate":
        query = query.filter_by(candidate_id=current_user.id)
    records = query.order_by(SkillVerification.verified_at.desc()).all()
    return jsonify(
        {
            "count": len(records),
            "verifications": [
                {
                    "id": v.id,
                    "code": v.verification_code,
                    "skill": v.skill.name if v.skill else "",
                    "level": v.verification_level,
                    "score": v.score_achieved,
                }
                for v in records
            ],
        }
    )
