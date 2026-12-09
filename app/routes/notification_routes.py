"""In-app notification center routes."""

from flask import Blueprint, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from app.models.notification import Notification
from app.services.notification_service import get_unread_summary, mark_all_read, mark_notification_read

notification_bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@notification_bp.route("/")
@login_required
def notification_list():
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(
        Notification.created_at.desc()
    ).all()
    return render_template("notifications/notification_list.html", notifications=notifications)


@notification_bp.route("/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_read(notif_id: int):
    mark_notification_read(notif_id, current_user.id)
    return redirect(url_for("notifications.notification_list"))


@notification_bp.route("/mark-all-read", methods=["POST"])
@login_required
def mark_all():
    mark_all_read(current_user.id)
    return redirect(url_for("notifications.notification_list"))



@notification_bp.route("/api/unread-count")
@login_required
def unread_count_api():
    """Return unread and total notifications JSON for the signed-in user."""
    payload = get_unread_summary(current_user.id)
    payload["user_id"] = current_user.id
    return jsonify(payload)
