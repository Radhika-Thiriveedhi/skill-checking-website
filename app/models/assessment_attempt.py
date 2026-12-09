"""AssessmentAttempt model tracking candidate test sessions and scores."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class AssessmentAttempt(db.Model):
    """Represents a timed attempt of an assessment by a candidate."""

    __tablename__ = "assessment_attempts"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=False)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assessment_assignments.id"), nullable=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    attempt_number = db.Column(db.Integer, default=1, nullable=False)
    status = db.Column(db.String(30), default="in_progress", nullable=False)
    started_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    submitted_at = db.Column(db.DateTime, nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    objective_score = db.Column(db.Float, default=0.0, nullable=False)
    subjective_score = db.Column(db.Float, default=0.0, nullable=False)
    total_score = db.Column(db.Float, default=0.0, nullable=False)
    max_score = db.Column(db.Float, default=100.0, nullable=False)
    percentage = db.Column(db.Float, default=0.0, nullable=False)
    passed = db.Column(db.Boolean, default=False, nullable=False)

    assessment = db.relationship("Assessment", back_populates="attempts")
    assignment = db.relationship("AssessmentAssignment", back_populates="attempts")
    candidate = db.relationship("User", foreign_keys=[candidate_id])
    answers = db.relationship(
        "CandidateAnswer", back_populates="attempt", cascade="all, delete-orphan"
    )
    evaluations = db.relationship("Evaluation", back_populates="attempt")

    @property
    def seconds_remaining(self) -> int:
        if not self.expires_at or self.status != "in_progress":
            return 0
        delta = self.expires_at - _utc_now()
        return max(0, int(delta.total_seconds()))

    @property
    def has_descriptive_pending(self) -> bool:
        if self.status == "graded":
            return False
        return any(
            ans.question and ans.question.question_type in ("descriptive", "code_snippet")
            for ans in self.answers
        )

    def __repr__(self) -> str:
        return f"<AssessmentAttempt id={self.id} candidate={self.candidate_id}>"
