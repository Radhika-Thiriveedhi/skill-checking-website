"""Evaluation model capturing evaluator decisions, rubric totals, and reviews."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Evaluation(db.Model):
    """Formal review of a practical submission or subjective assessment attempt."""

    __tablename__ = "evaluations"

    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey("project_submissions.id"), nullable=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("assessment_attempts.id"), nullable=True)
    evaluator_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total_score = db.Column(db.Float, default=0.0, nullable=False)
    max_score = db.Column(db.Float, default=100.0, nullable=False)
    percentage = db.Column(db.Float, default=0.0, nullable=False)
    decision = db.Column(db.String(40), nullable=False, default="approved")
    summary_comments = db.Column(db.Text, default="")
    strengths = db.Column(db.Text, default="")
    improvements = db.Column(db.Text, default="")
    evaluated_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    submission = db.relationship("ProjectSubmission", back_populates="evaluations")
    attempt = db.relationship("AssessmentAttempt", back_populates="evaluations")
    evaluator = db.relationship("User", foreign_keys=[evaluator_id])
    candidate = db.relationship("User", foreign_keys=[candidate_id])
    criteria_scores = db.relationship(
        "EvaluationCriteria",
        back_populates="evaluation",
        order_by="EvaluationCriteria.order_index",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Evaluation id={self.id} decision={self.decision}>"
