"""AssessmentSection model organizing questions into thematic sections."""

from extensions import db


class AssessmentSection(db.Model):
    """Named section inside an assessment (e.g., Core Syntax, Debugging)."""

    __tablename__ = "assessment_sections"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=False)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text, default="")
    order_index = db.Column(db.Integer, default=1, nullable=False)
    weight_marks = db.Column(db.Integer, default=0)

    assessment = db.relationship("Assessment", back_populates="sections")
    questions = db.relationship(
        "AssessmentQuestion",
        back_populates="section",
        order_by="AssessmentQuestion.order_index",
    )

    def __repr__(self) -> str:
        return f"<AssessmentSection {self.title}>"
