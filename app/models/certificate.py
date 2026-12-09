"""Certificate model representing issued verifiable skill credentials."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Certificate(db.Model):
    """Issued practical skill certificate with unique lookup code and PDF path."""

    __tablename__ = "certificates"

    id = db.Column(db.Integer, primary_key=True)
    verification_id = db.Column(db.Integer, db.ForeignKey("skill_verifications.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    issued_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    certificate_code = db.Column(db.String(60), unique=True, nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    level = db.Column(db.String(40), default="Proficient", nullable=False)
    score = db.Column(db.Float, default=0.0, nullable=False)
    pdf_path = db.Column(db.String(300), nullable=True)
    is_valid = db.Column(db.Boolean, default=True, nullable=False)
    issued_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    verification = db.relationship("SkillVerification", back_populates="certificates")
    candidate = db.relationship("User", foreign_keys=[candidate_id])
    skill = db.relationship("Skill")
    issuer = db.relationship("User", foreign_keys=[issued_by])
    organization = db.relationship("Organization")

    def __repr__(self) -> str:
        return f"<Certificate {self.certificate_code}>"
