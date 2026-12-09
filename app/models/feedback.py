"""Feedback model capturing mentor and evaluator feedback messages."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Feedback(db.Model):
    """Structured constructive feedback between evaluators and candidates."""

    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    submission_id = db.Column(db.Integer, db.ForeignKey("project_submissions.id"), nullable=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("assessment_attempts.id"), nullable=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluations.id"), nullable=True)
    category = db.Column(db.String(50), default="code_review", nullable=False)
    rating = db.Column(db.Integer, nullable=True)
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    sender = db.relationship("User", foreign_keys=[sender_id])
    recipient = db.relationship("User", foreign_keys=[recipient_id])
    submission = db.relationship("ProjectSubmission")
    attempt = db.relationship("AssessmentAttempt")
    evaluation = db.relationship("Evaluation")

    def __repr__(self) -> str:
        return f"<Feedback id={self.id} subject={self.subject}>"
