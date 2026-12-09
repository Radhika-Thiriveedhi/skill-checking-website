"""ProjectSubmission model tracking candidate practical project deliveries."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ProjectSubmission(db.Model):
    """Candidate's submission for a practical task with versioning and links."""

    __tablename__ = "project_submissions"

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("practical_tasks.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    version_number = db.Column(db.Integer, default=1, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    github_url = db.Column(db.String(255), default="")
    live_demo_url = db.Column(db.String(255), default="")
    tech_stack = db.Column(db.String(200), default="")
    status = db.Column(db.String(40), default="submitted", nullable=False)
    submitted_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    task = db.relationship("PracticalTask", back_populates="submissions")
    candidate = db.relationship("User", foreign_keys=[candidate_id])
    files = db.relationship(
        "SubmissionFile", back_populates="submission", cascade="all, delete-orphan"
    )
    evaluations = db.relationship(
        "Evaluation",
        back_populates="submission",
        order_by="desc(Evaluation.evaluated_at)",
        cascade="all, delete-orphan",
    )

    @property
    def latest_evaluation(self):
        return self.evaluations[0] if self.evaluations else None

    def __repr__(self) -> str:
        return f"<ProjectSubmission id={self.id} v{self.version_number}>"
