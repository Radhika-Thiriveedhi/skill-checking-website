"""Certificate listing, display, PDF export download, and public verification routes."""

import os
from flask import Blueprint, abort, flash, jsonify, render_template, request, send_file
from flask_login import current_user, login_required
from extensions import db
from app.models.certificate import Certificate
from app.services.certificate_service import generate_certificate_pdf, verify_certificate_by_code

certificate_bp = Blueprint("certificates", __name__, url_prefix="/certificates")


@certificate_bp.route("/")
@login_required
def certificate_list():
    if current_user.role == "candidate":
        certificates = Certificate.query.filter_by(candidate_id=current_user.id).order_by(
            Certificate.issued_at.desc()
        ).all()
    else:
        certificates = Certificate.query.order_by(Certificate.issued_at.desc()).all()
    return render_template("certificates/certificate_list.html", certificates=certificates)


@certificate_bp.route("/<int:cert_id>")
@login_required
def certificate_details(cert_id: int):
    cert = db.session.get(Certificate, cert_id)
    if not cert:
        abort(404)
    return render_template("certificates/certificate_details.html", certificate=cert)


@certificate_bp.route("/<int:cert_id>/download")
@login_required
def download_certificate(cert_id: int):
    cert = db.session.get(Certificate, cert_id)
    if not cert:
        abort(404)
    if not cert.pdf_path or not os.path.isfile(cert.pdf_path):
        generate_certificate_pdf(cert)
    return send_file(cert.pdf_path, as_attachment=True, download_name=f"{cert.certificate_code}.pdf")


@certificate_bp.route("/verify", methods=["GET", "POST"])
@certificate_bp.route("/verify/<string:code>", methods=["GET"])
def verify_certificate(code: str | None = None):
    lookup_code = code or request.values.get("code", "").strip()
    certificate = None
    searched = False
    if lookup_code:
        searched = True
        certificate = verify_certificate_by_code(lookup_code)
        if not certificate:
            flash(f"No SkillProof certificate found for ID '{lookup_code}'.", "warning")
    return render_template(
        "certificates/verify_certificate.html",
        certificate=certificate,
        lookup_code=lookup_code,
        searched=searched,
    )



@certificate_bp.route("/api/verify/<string:code>")
def api_verify_certificate(code: str):
    cert = verify_certificate_by_code(code)
    if not cert:
        return jsonify({"valid": False, "error": "Certificate code not found"}), 404
    return jsonify(
        {
            "valid": bool(cert.is_valid),
            "code": cert.certificate_code,
            "level": cert.level,
            "score": cert.score,
            "skill": cert.skill.name if cert.skill else "",
            "candidate": cert.candidate.full_name if cert.candidate else "",
        }
    )
