"""Skill model representing individual verifiable competencies."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Skill(db.Model):
    """Individual technical or soft skill tracked and verified on SkillProof."""

    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("skill_categories.id"), nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default="")
    difficulty_level = db.Column(db.String(40), default="Intermediate")
    passing_score_threshold = db.Column(db.Integer, default=70)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    category = db.relationship("SkillCategory", back_populates="skills")
    candidate_skills = db.relationship("CandidateSkill", back_populates="skill", cascade="all, delete-orphan")
    assessments = db.relationship("Assessment", back_populates="skill")
    practical_tasks = db.relationship("PracticalTask", back_populates="skill")

    def __repr__(self) -> str:
        return f"<Skill {self.name}>"
