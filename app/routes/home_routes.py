"""Public landing, about, and contact routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from app.models.assessment import Assessment
from app.models.organization import Organization
from app.models.skill import Skill
from app.models.skill_verification import SkillVerification
from app.models.user import User

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    """Render SkillProof editorial homepage with live platform statistics."""
    stats = {
        "candidates": User.query.filter_by(role="candidate").count(),
        "evaluators": User.query.filter_by(role="evaluator").count(),
        "organizations": Organization.query.count(),
        "verifications": SkillVerification.query.filter_by(status="verified").count(),
        "assessments": Assessment.query.filter_by(is_published=True).count(),
        "skills": Skill.query.filter_by(is_active=True).count(),
    }
    featured_skills = Skill.query.filter_by(is_active=True).limit(6).all()
    recent_verifications = (
        SkillVerification.query.filter_by(status="verified")
        .order_by(SkillVerification.verified_at.desc())
        .limit(4)
        .all()
    )
    return render_template(
        "index.html",
        stats=stats,
        featured_skills=featured_skills,
        recent_verifications=recent_verifications,
    )


@home_bp.route("/about")
def about():
    """Explain the practical verification philosophy and evaluation rubrics."""
    return render_template("about.html")


@home_bp.route("/contact", methods=["GET", "POST"])
def contact():
    """Handle public contact inquiries."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        if not name or not email or not message:
            flash("Please complete your name, email, and message.", "warning")
        else:
            flash(f"Thank you, {name}. Our SkillProof team has received your inquiry.", "success")
            return redirect(url_for("home.contact"))
    return render_template("contact.html")



@home_bp.route("/health")
def health():
    return jsonify({"status": "ok", "application": "SkillProof"})


@home_bp.route("/api/overview")
def api_overview():
    return jsonify(
        {
            "status": "ok",
            "counts": {
                "candidates": User.query.filter_by(role="candidate").count(),
                "evaluators": User.query.filter_by(role="evaluator").count(),
                "organizations": Organization.query.count(),
                "skills": Skill.query.filter_by(is_active=True).count(),
                "assessments": Assessment.query.filter_by(is_published=True).count(),
                "verifications": SkillVerification.query.filter_by(status="verified").count(),
            },
        }
    )
