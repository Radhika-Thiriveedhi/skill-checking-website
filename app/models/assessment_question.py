"""AssessmentQuestion model for MCQ, descriptive, and code questions."""

from extensions import db


class AssessmentQuestion(db.Model):
    """Individual question belonging to an assessment and optional section/skill."""

    __tablename__ = "assessment_questions"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey("assessment_sections.id"), nullable=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=True)
    question_type = db.Column(db.String(30), nullable=False, default="mcq")
    prompt = db.Column(db.Text, nullable=False)
    code_context = db.Column(db.Text, default="")
    explanation = db.Column(db.Text, default="")
    marks = db.Column(db.Integer, default=10, nullable=False)
    order_index = db.Column(db.Integer, default=1, nullable=False)
    expected_keywords = db.Column(db.String(255), default="")

    assessment = db.relationship("Assessment", back_populates="questions")
    section = db.relationship("AssessmentSection", back_populates="questions")
    skill = db.relationship("Skill")
    options = db.relationship(
        "AssessmentOption",
        back_populates="question",
        order_by="AssessmentOption.order_index",
        cascade="all, delete-orphan",
    )
    answers = db.relationship(
        "CandidateAnswer", back_populates="question", cascade="all, delete-orphan"
    )

    @property
    def correct_option(self):
        for opt in self.options:
            if opt.is_correct:
                return opt
        return None

    def __repr__(self) -> str:
        return f"<AssessmentQuestion id={self.id} type={self.question_type}>"
