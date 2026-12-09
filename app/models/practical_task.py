"""PracticalTask model defining hands-on real-world engineering challenges."""

from datetime import datetime, timezone
import json
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PracticalTask(db.Model):
    """Real-world project task assigned alongside or independently of assessments."""

    __tablename__ = "practical_tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False)
    deliverables = db.Column(db.Text, default="GitHub repository link, source archive, and README")
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    difficulty = db.Column(db.String(40), default="Intermediate")
    max_score = db.Column(db.Integer, default=100, nullable=False)
    deadline_days = db.Column(db.Integer, default=7, nullable=False)
    due_date = db.Column(db.DateTime, nullable=True)
    rubric_template_json = db.Column(db.Text, default="[]")
    starter_attachment_path = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    assessment = db.relationship("Assessment", back_populates="practical_tasks")
    skill = db.relationship("Skill", back_populates="practical_tasks")
    organization = db.relationship("Organization", back_populates="practical_tasks")
    creator = db.relationship("User", foreign_keys=[created_by])
    submissions = db.relationship(
        "ProjectSubmission", back_populates="task", cascade="all, delete-orphan"
    )

    @property
    def rubric_items(self) -> list:
        try:
            items = json.loads(self.rubric_template_json or "[]")
            if isinstance(items, list) and items:
                return items
        except (TypeError, ValueError):
            pass
        return [
            {"name": "Code Correctness", "max_marks": 30},
            {"name": "Problem Solving", "max_marks": 25},
            {"name": "Code Quality", "max_marks": 20},
            {"name": "Error Handling", "max_marks": 15},
            {"name": "Documentation", "max_marks": 10},
        ]

    def __repr__(self) -> str:
        return f"<PracticalTask {self.title}>"
