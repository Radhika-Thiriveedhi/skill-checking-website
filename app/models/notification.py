"""Notification model delivering real-time in-app alerts to users."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Notification(db.Model):
    """User-scoped platform notifications for assignments, reviews, and badges."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), default="system", nullable=False)
    link_url = db.Column(db.String(255), default="/dashboard")
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    user = db.relationship("User", back_populates="notifications")

    def __repr__(self) -> str:
        return f"<Notification id={self.id} user={self.user_id} read={self.is_read}>"
