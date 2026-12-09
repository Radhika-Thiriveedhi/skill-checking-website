"""CandidateAnswer model storing candidate responses per question in an attempt."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CandidateAnswer(db.Model):
    """Stores either a selected MCQ option or descriptive text answer."""

    __tablename__ = "candidate_answers"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("assessment_attempts.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("assessment_questions.id"), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey("assessment_options.id"), nullable=True)
    answer_text = db.Column(db.Text, default="")
    is_correct = db.Column(db.Boolean, nullable=True)
    marks_awarded = db.Column(db.Float, default=0.0, nullable=False)
    evaluator_note = db.Column(db.Text, default="")
    saved_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    attempt = db.relationship("AssessmentAttempt", back_populates="answers")
    question = db.relationship("AssessmentQuestion", back_populates="answers")
    selected_option = db.relationship("AssessmentOption")

    __table_args__ = (
        db.UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question_answer"),
    )

    def __repr__(self) -> str:
        return f"<CandidateAnswer attempt={self.attempt_id} question={self.question_id}>"
