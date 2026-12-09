"""EvaluationCriteria model storing itemized rubric criterion scores."""

from extensions import db


class EvaluationCriteria(db.Model):
    """Individual rubric line item inside an evaluation."""

    __tablename__ = "evaluation_criteria"

    id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluations.id"), nullable=False)
    criterion_name = db.Column(db.String(140), nullable=False)
    max_marks = db.Column(db.Float, nullable=False, default=20.0)
    awarded_marks = db.Column(db.Float, nullable=False, default=0.0)
    remarks = db.Column(db.Text, default="")
    order_index = db.Column(db.Integer, default=1, nullable=False)

    evaluation = db.relationship("Evaluation", back_populates="criteria_scores")

    def __repr__(self) -> str:
        return f"<EvaluationCriteria {self.criterion_name}: {self.awarded_marks}/{self.max_marks}>"
