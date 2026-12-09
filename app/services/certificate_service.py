"""Certificate issuance and ReportLab PDF rendering service."""

import os
from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from extensions import db
from app.models.certificate import Certificate
from app.models.skill_verification import SkillVerification
from app.services.notification_service import create_notification, log_activity
from app.utils.date_helpers import format_date
from app.utils.token_generator import generate_certificate_code


def generate_certificate_pdf(cert: Certificate) -> str:
    """Render an authentic, warm editorial PDF certificate using ReportLab."""
    export_dir = current_app.config["CERTIFICATE_EXPORT_DIR"]
    os.makedirs(export_dir, exist_ok=True)
    filename = f"{cert.certificate_code}.pdf"
    pdf_path = os.path.join(export_dir, filename)

    page_w, page_h = landscape(A4)
    c = canvas.Canvas(pdf_path, pagesize=landscape(A4))

    # Warm Alabaster background
    c.setFillColor(colors.HexColor("#FAF8F5"))
    c.rect(0, 0, page_w, page_h, fill=1, stroke=0)

    # Outer Forest Emerald frame & inner Terracotta hairline
    c.setStrokeColor(colors.HexColor("#1B4D3E"))
    c.setLineWidth(4)
    c.rect(28, 28, page_w - 56, page_h - 56, fill=0, stroke=1)

    c.setStrokeColor(colors.HexColor("#C2593F"))
    c.setLineWidth(1.2)
    c.rect(38, 38, page_w - 76, page_h - 76, fill=0, stroke=1)

    # Brand header
    c.setFillColor(colors.HexColor("#1B4D3E"))
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(page_w / 2, page_h - 82, "SKILLPROOF · PRACTICAL SKILL VERIFICATION PLATFORM")

    c.setFillColor(colors.HexColor("#C2593F"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(page_w / 2, page_h - 104, "CERTIFICATE OF VERIFIED PRACTICAL COMPETENCY")

    # Main Title
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Times-Bold", 34)
    c.drawCentredString(page_w / 2, page_h - 165, cert.candidate.full_name)

    c.setFillColor(colors.HexColor("#57534E"))
    c.setFont("Helvetica", 13)
    c.drawCentredString(
        page_w / 2,
        page_h - 198,
        "has successfully demonstrated practical mastery through evaluated evidence and assessment in",
    )

    # Skill & Level banner
    c.setFillColor(colors.HexColor("#1B4D3E"))
    c.setFont("Times-Bold", 26)
    c.drawCentredString(page_w / 2, page_h - 245, f"{cert.skill.name} — {cert.level} Tier")

    # Score & Org info
    org_name = cert.organization.name if cert.organization else "SkillProof Independent Guild"
    c.setFillColor(colors.HexColor("#44403C"))
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(
        page_w / 2,
        page_h - 282,
        f"Evaluated Score: {cert.score:.1f}%   |   Issuing Body: {org_name}",
    )

    # Divider
    c.setStrokeColor(colors.HexColor("#D6D0C4"))
    c.setLineWidth(1)
    c.line(120, 145, page_w - 120, 145)

    # Signature / Verification metadata footer
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(90, 118, f"Verified By: {cert.issuer.full_name}")
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor("#57534E"))
    c.drawString(90, 102, f"Issued On: {format_date(cert.issued_at)}")

    c.setFillColor(colors.HexColor("#1B4D3E"))
    c.setFont("Courier-Bold", 11)
    c.drawRightString(page_w - 90, 118, f"Verification ID: {cert.certificate_code}")
    c.setFont("Helvetica", 9.5)
    c.setFillColor(colors.HexColor("#57534E"))
    c.drawRightString(page_w - 90, 102, "Verify authenticity at /certificates/verify")

    # Seal badge
    c.setFillColor(colors.HexColor("#C2593F"))
    c.circle(page_w / 2, 105, 30, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#FAF8F5"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(page_w / 2, 108, "VERIFIED")
    c.drawCentredString(page_w / 2, 96, f"{int(round(cert.score))}%")

    c.showPage()
    c.save()

    cert.pdf_path = pdf_path
    db.session.commit()
    return pdf_path


def issue_certificate(verification: SkillVerification, generate_pdf: bool = True) -> Certificate:
    """Issue a Certificate linked to a verified skill record."""
    existing = Certificate.query.filter_by(verification_id=verification.id, is_valid=True).first()
    if existing:
        if generate_pdf and (not existing.pdf_path or not os.path.isfile(existing.pdf_path)):
            generate_certificate_pdf(existing)
        return existing

    code = generate_certificate_code(verification.skill.slug if verification.skill else "SKL")
    cert = Certificate(
        verification_id=verification.id,
        candidate_id=verification.candidate_id,
        skill_id=verification.skill_id,
        issued_by=verification.evaluator_id,
        organization_id=verification.organization_id,
        certificate_code=code,
        title=f"{verification.skill.name} Practical Competency Certificate",
        level=verification.verification_level,
        score=verification.score_achieved,
        is_valid=True,
    )
    db.session.add(cert)
    db.session.flush()

    if generate_pdf:
        generate_certificate_pdf(cert)

    create_notification(
        user_id=verification.candidate_id,
        title="Certificate Issued",
        message=f"Certificate {code} for {verification.skill.name} is now ready to download.",
        category="verification",
        link_url=f"/certificates/{cert.id}",
    )
    log_activity(
        verification.evaluator_id,
        "issued_certificate",
        "certificate",
        cert.id,
        f"Issued {code} to candidate #{verification.candidate_id}",
    )
    db.session.commit()
    return cert


def verify_certificate_by_code(code: str) -> Certificate | None:
    """Look up a certificate using its public verification ID (case-insensitive)."""
    if not code:
        return None
    normalized = code.strip().upper()
    return Certificate.query.filter_by(certificate_code=normalized).first()



def list_certificates_by_status(is_valid: bool = True, limit: int = 50) -> list[Certificate]:
    """Return certificates filtered by validity state ordered newest-first."""
    return (
        Certificate.query.filter_by(is_valid=bool(is_valid))
        .order_by(Certificate.issued_at.desc())
        .limit(max(1, min(int(limit), 200)))
        .all()
    )



def count_valid_certificates_for_skill(skill_name: str) -> int:
    """Count active unrevoked certificates matching a skill title."""
    return Certificate.query.filter_by(skill_name=skill_name, is_valid=True).count()
