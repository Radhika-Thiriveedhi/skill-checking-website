"""AssessmentOption model representing multiple-choice choices."""

from extensions import db


class AssessmentOption(db.Model):
    """Option choice for an objective multiple-choice question."""

    __tablename__ = "assessment_options"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("assessment_questions.id"), nullable=False)
    option_label = db.Column(db.String(8), default="A", nullable=False)
    option_text = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, default=False, nullable=False)
    order_index = db.Column(db.Integer, default=1, nullable=False)

    question = db.relationship("AssessmentQuestion", back_populates="options")

    def __repr__(self) -> str:
        return f"<AssessmentOption {self.option_label} q={self.question_id}>"
