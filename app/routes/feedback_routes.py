"""Evaluator and mentor feedback routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.forms.feedback_forms import FeedbackForm
from app.models.feedback import Feedback
from app.models.user import User
from app.services.feedback_service import mark_feedback_read, send_feedback

feedback_bp = Blueprint("feedback", __name__, url_prefix="/feedback")


@feedback_bp.route("/")
@login_required
def feedback_list():
    received = Feedback.query.filter_by(recipient_id=current_user.id).order_by(Feedback.created_at.desc()).all()
    sent = Feedback.query.filter_by(sender_id=current_user.id).order_by(Feedback.created_at.desc()).all()
    return render_template("feedback/feedback_list.html", received=received, sent=sent)


@feedback_bp.route("/submit", methods=["GET", "POST"])
@login_required
def submit_feedback():
    form = FeedbackForm()
    recipients = User.query.filter(User.id != current_user.id, User.is_active.is_(True)).order_by(
        User.full_name.asc()
    ).all()
    form.recipient_id.choices = [(u.id, f"{u.full_name} ({u.role_label})") for u in recipients]

    if not form.is_submitted() and request.args.get("recipient_id", type=int):
        form.recipient_id.data = request.args.get("recipient_id", type=int)

    if form.validate_on_submit():
        send_feedback(
            sender_id=current_user.id,
            recipient_id=form.recipient_id.data,
            subject=form.subject.data,
            message=form.message.data,
            category=form.category.data,
            rating=int(form.rating.data) if form.rating.data else None,
        )
        flash("Feedback sent.", "success")
        return redirect(url_for("feedback.feedback_list"))
    return render_template("feedback/submit_feedback.html", form=form)


@feedback_bp.route("/<int:feedback_id>/read", methods=["POST"])
@login_required
def mark_read(feedback_id: int):
    mark_feedback_read(feedback_id, current_user.id)
    return redirect(url_for("feedback.feedback_list"))



@feedback_bp.route("/api/summary")
@login_required
def feedback_summary_api():
    """Return inbox/sent feedback counts for the authenticated user."""
    received = Feedback.query.filter_by(recipient_id=current_user.id).count()
    unread = Feedback.query.filter_by(recipient_id=current_user.id, is_read=False).count()
    sent = Feedback.query.filter_by(sender_id=current_user.id).count()
    return jsonify({"received": received, "unread": unread, "sent": sent, "read": max(0, received - unread)})
