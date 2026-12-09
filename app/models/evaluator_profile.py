"""Evaluator profile model storing domain specialization and credentials."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class EvaluatorProfile(db.Model):
    """Profile metadata for technical evaluators and skill assessors."""

    __tablename__ = "evaluator_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    title = db.Column(db.String(140), default="Technical Evaluator")
    specialty = db.Column(db.String(180), default="Software Engineering")
    years_experience = db.Column(db.Integer, default=3)
    bio = db.Column(db.Text, default="")
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=True)
    credentials_summary = db.Column(db.Text, default="")
    is_approved = db.Column(db.Boolean, default=True, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    user = db.relationship("User", back_populates="evaluator_profile")
    organization = db.relationship("Organization", back_populates="evaluators")

    def __repr__(self) -> str:
        return f"<EvaluatorProfile user_id={self.user_id}>"
