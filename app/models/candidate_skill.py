"""CandidateSkill model tracking candidate-declared skills and verification flags."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CandidateSkill(db.Model):
    """Links a candidate user to a skill with self-rating and verification state."""

    __tablename__ = "candidate_skills"

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    self_rating = db.Column(db.String(40), default="Intermediate")
    years_used = db.Column(db.Float, default=1.0)
    evidence_note = db.Column(db.Text, default="")
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    verified_level = db.Column(db.String(40), nullable=True)
    added_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    candidate = db.relationship("User", back_populates="candidate_skills")
    skill = db.relationship("Skill", back_populates="candidate_skills")

    __table_args__ = (
        db.UniqueConstraint("candidate_id", "skill_id", name="uq_candidate_skill"),
    )

    def __repr__(self) -> str:
        return f"<CandidateSkill candidate={self.candidate_id} skill={self.skill_id}>"
