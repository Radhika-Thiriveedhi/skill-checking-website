"""SkillVerification model recording earned verified skills and evidence links."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class SkillVerification(db.Model):
    """Official verification record linking a candidate's skill to evaluator proof."""

    __tablename__ = "skill_verifications"

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    evaluator_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    assessment_attempt_id = db.Column(db.Integer, db.ForeignKey("assessment_attempts.id"), nullable=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluations.id"), nullable=True)
    verification_level = db.Column(db.String(40), default="Proficient", nullable=False)
    badge_title = db.Column(db.String(120), default="Verified Practitioner")
    score_achieved = db.Column(db.Float, default=0.0, nullable=False)
    status = db.Column(db.String(30), default="verified", nullable=False)
    verification_code = db.Column(db.String(60), unique=True, nullable=False, index=True)
    notes = db.Column(db.Text, default="")
    verified_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=True)

    candidate = db.relationship("User", foreign_keys=[candidate_id])
    skill = db.relationship("Skill")
    evaluator = db.relationship("User", foreign_keys=[evaluator_id])
    organization = db.relationship("Organization")
    assessment_attempt = db.relationship("AssessmentAttempt")
    evaluation = db.relationship("Evaluation")
    certificates = db.relationship("Certificate", back_populates="verification")

    def __repr__(self) -> str:
        return f"<SkillVerification {self.verification_code} ({self.status})>"
