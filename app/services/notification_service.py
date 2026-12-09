"""Notification and activity audit logging services."""

from extensions import db
from app.models.activity_log import ActivityLog
from app.models.notification import Notification


def create_notification(
    user_id: int,
    title: str,
    message: str,
    category: str = "system",
    link_url: str = "/dashboard",
    commit: bool = False,
) -> Notification:
    """Create an in-app notification for a target user."""
    notif = Notification(
        user_id=user_id,
        title=title[:160],
        message=message,
        category=category,
        link_url=link_url or "/dashboard",
    )
    db.session.add(notif)
    if commit:
        db.session.commit()
    return notif


def log_activity(
    user_id: int | None,
    action: str,
    entity_type: str = "system",
    entity_id: int | None = None,
    details: str = "",
    ip_address: str = "127.0.0.1",
    commit: bool = False,
) -> ActivityLog:
    """Record an auditable activity entry."""
    entry = ActivityLog(
        user_id=user_id,
        action=action[:100],
        entity_type=entity_type[:60],
        entity_id=entity_id,
        details=details,
        ip_address=ip_address,
    )
    db.session.add(entry)
    if commit:
        db.session.commit()
    return entry


def mark_notification_read(notif_id: int, user_id: int) -> bool:
    """Mark a single notification owned by user_id as read."""
    notif = Notification.query.filter_by(id=notif_id, user_id=user_id).first()
    if not notif:
        return False
    notif.is_read = True
    db.session.commit()
    return True


def mark_all_read(user_id: int) -> int:
    """Mark all unread notifications for user_id as read."""
    updated = Notification.query.filter_by(user_id=user_id, is_read=False).update(
        {"is_read": True}
    )
    db.session.commit()
    return updated



def get_unread_summary(user_id: int) -> dict:
    """Compute unread, read, and total notification breakdown for a user ID."""
    unread = Notification.query.filter_by(user_id=user_id, is_read=False).count()
    total = Notification.query.filter_by(user_id=user_id).count()
    return {"unread": unread, "total": total, "read": max(0, total - unread)}
