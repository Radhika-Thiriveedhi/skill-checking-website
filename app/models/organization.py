"""Organization model representing companies, studios, or institutions."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Organization(db.Model):
    """Hiring organization or educational institution using SkillProof."""

    __tablename__ = "organizations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(160), unique=True, nullable=False, index=True)
    industry = db.Column(db.String(100), default="Technology & Software")
    website = db.Column(db.String(255), default="")
    location = db.Column(db.String(120), default="")
    description = db.Column(db.Text, default="")
    contact_email = db.Column(db.String(150), default="")
    logo_path = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    creator = db.relationship("User", foreign_keys=[created_by])
    members = db.relationship(
        "OrganizationMember", back_populates="organization", cascade="all, delete-orphan"
    )
    evaluators = db.relationship("EvaluatorProfile", back_populates="organization")
    assessments = db.relationship("Assessment", back_populates="organization")
    practical_tasks = db.relationship("PracticalTask", back_populates="organization")

    def __repr__(self) -> str:
        return f"<Organization {self.name}>"
