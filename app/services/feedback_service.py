"""Constructive feedback delivery and read-state service."""

from extensions import db
from app.models.feedback import Feedback
from app.services.notification_service import create_notification, log_activity


def send_feedback(
    sender_id: int,
    recipient_id: int,
    subject: str,
    message: str,
    category: str = "code_review",
    rating: int | None = None,
    submission_id: int | None = None,
    attempt_id: int | None = None,
) -> Feedback:
    """Create a feedback record and notify the recipient."""
    entry = Feedback(
        sender_id=sender_id,
        recipient_id=recipient_id,
        submission_id=submission_id,
        attempt_id=attempt_id,
        category=category,
        rating=int(rating) if rating else None,
        subject=subject.strip(),
        message=message.strip(),
    )
    db.session.add(entry)
    db.session.flush()

    create_notification(
        user_id=recipient_id,
        title=f"New Feedback: {entry.subject}",
        message=entry.message[:140],
        category="evaluation",
        link_url="/feedback",
    )
    log_activity(sender_id, "sent_feedback", "feedback", entry.id, f"To user #{recipient_id}")
    db.session.commit()
    return entry


def mark_feedback_read(feedback_id: int, user_id: int) -> bool:
    """Mark a feedback item read by its recipient."""
    item = Feedback.query.filter_by(id=feedback_id, recipient_id=user_id).first()
    if not item:
        return False
    item.is_read = True
    db.session.commit()
    return True
