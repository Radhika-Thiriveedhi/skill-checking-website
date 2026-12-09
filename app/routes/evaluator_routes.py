"""Evaluator directory and profile dispatch routes."""

from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import login_required
from extensions import db
from app.models.evaluator_profile import EvaluatorProfile
from app.models.user import User

evaluator_bp = Blueprint("evaluators", __name__, url_prefix="/evaluators")


@evaluator_bp.route("/")
@login_required
def evaluator_directory():
    return redirect(url_for("evaluations.evaluation_queue"))


@evaluator_bp.route("/<int:evaluator_id>")
@login_required
def evaluator_details(evaluator_id: int):
    user = db.session.get(User, evaluator_id)
    if not user or user.role not in ("evaluator", "org_admin", "super_admin"):
        abort(404)
    profile = user.evaluator_profile or EvaluatorProfile(user_id=user.id)
    return render_template("profile/evaluator_profile.html", user=user, profile=profile)
