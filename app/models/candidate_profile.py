"""Candidate profile model storing education, experience, links, and resume."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CandidateProfile(db.Model):
    """Extended profile details for candidates seeking practical skill verification."""

    __tablename__ = "candidate_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    headline = db.Column(db.String(180), default="Practical Software Practitioner")
    bio = db.Column(db.Text, default="")
    location = db.Column(db.String(120), default="")
    phone = db.Column(db.String(30), default="")
    education = db.Column(db.Text, default="")
    experience_years = db.Column(db.Float, default=0.0)
    experience_summary = db.Column(db.Text, default="")
    github_url = db.Column(db.String(255), default="")
    linkedin_url = db.Column(db.String(255), default="")
    portfolio_url = db.Column(db.String(255), default="")
    resume_path = db.Column(db.String(255), nullable=True)
    availability_status = db.Column(db.String(60), default="Open to Verification & Roles")
    is_public = db.Column(db.Boolean, default=True, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    user = db.relationship("User", back_populates="candidate_profile")

    def __repr__(self) -> str:
        return f"<CandidateProfile user_id={self.user_id}>"
