"""SubmissionFile model storing uploaded code/evidence artifacts per submission."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class SubmissionFile(db.Model):
    """Metadata for files uploaded by candidates as practical project evidence."""

    __tablename__ = "submission_files"

    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey("project_submissions.id"), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer, default=0, nullable=False)
    file_type = db.Column(db.String(60), default="file")
    uploaded_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    submission = db.relationship("ProjectSubmission", back_populates="files")

    @property
    def formatted_size(self) -> str:
        if self.file_size < 1024:
            return f"{self.file_size} B"
        if self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        return f"{self.file_size / (1024 * 1024):.1f} MB"

    def __repr__(self) -> str:
        return f"<SubmissionFile {self.original_filename}>"
