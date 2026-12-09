"""Assessment model defining timed tests composed of sections and questions."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Assessment(db.Model):
    """Skill assessment containing objective and descriptive questions."""

    __tablename__ = "assessments"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default="")
    instructions = db.Column(db.Text, default="Read each prompt carefully and manage your timer.")
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    difficulty = db.Column(db.String(40), default="Intermediate")
    duration_minutes = db.Column(db.Integer, default=30, nullable=False)
    total_marks = db.Column(db.Integer, default=100, nullable=False)
    passing_marks = db.Column(db.Integer, default=65, nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)
    allow_retake = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    organization = db.relationship("Organization", back_populates="assessments")
    skill = db.relationship("Skill", back_populates="assessments")
    creator = db.relationship("User", foreign_keys=[created_by])
    sections = db.relationship(
        "AssessmentSection",
        back_populates="assessment",
        order_by="AssessmentSection.order_index",
        cascade="all, delete-orphan",
    )
    questions = db.relationship(
        "AssessmentQuestion",
        back_populates="assessment",
        order_by="AssessmentQuestion.order_index",
        cascade="all, delete-orphan",
    )
    assignments = db.relationship(
        "AssessmentAssignment", back_populates="assessment", cascade="all, delete-orphan"
    )
    attempts = db.relationship(
        "AssessmentAttempt", back_populates="assessment", cascade="all, delete-orphan"
    )
    practical_tasks = db.relationship("PracticalTask", back_populates="assessment")

    @property
    def question_count(self) -> int:
        return len(self.questions)

    @property
    def computed_total_marks(self) -> int:
        if self.questions:
            return sum(q.marks for q in self.questions)
        return self.total_marks

    def __repr__(self) -> str:
        return f"<Assessment {self.title}>"
