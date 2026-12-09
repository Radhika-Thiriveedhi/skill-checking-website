"""AssessmentAssignment model assigning assessments to candidates."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class AssessmentAssignment(db.Model):
    """Tracks assessment assignments issued by evaluators or org admins."""

    __tablename__ = "assessment_assignments"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    due_date = db.Column(db.DateTime, nullable=True)
    max_attempts = db.Column(db.Integer, default=2, nullable=False)
    status = db.Column(db.String(30), default="assigned", nullable=False)
    notes = db.Column(db.Text, default="")
    assigned_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    assessment = db.relationship("Assessment", back_populates="assignments")
    candidate = db.relationship("User", foreign_keys=[candidate_id])
    assigner = db.relationship("User", foreign_keys=[assigned_by])
    organization = db.relationship("Organization")
    attempts = db.relationship("AssessmentAttempt", back_populates="assignment")

    def __repr__(self) -> str:
        return f"<AssessmentAssignment id={self.id} candidate={self.candidate_id}>"
