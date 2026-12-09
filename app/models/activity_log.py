"""ActivityLog model capturing system audit events across all roles."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ActivityLog(db.Model):
    """Immutable audit log of significant user and administrative actions."""

    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(60), default="system")
    entity_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text, default="")
    ip_address = db.Column(db.String(64), default="127.0.0.1")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False, index=True)

    user = db.relationship("User", foreign_keys=[user_id])

    def __repr__(self) -> str:
        return f"<ActivityLog {self.action} ({self.entity_type})>"
