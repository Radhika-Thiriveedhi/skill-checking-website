"""Candidate, evaluator, edit, and public portfolio profile routes."""

import os
from flask import Blueprint, abort, current_app, flash, redirect, render_template, send_file, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.profile_forms import CandidateProfileForm, EvaluatorProfileForm
from app.models.candidate_profile import CandidateProfile
from app.models.evaluator_profile import EvaluatorProfile
from app.models.organization import Organization
from app.models.user import User
from app.services.candidate_service import get_candidate_summary, get_or_create_candidate_profile
from app.services.notification_service import log_activity
from app.utils.constants import ALLOWED_IMAGE_EXTENSIONS, ALLOWED_RESUME_EXTENSIONS
from app.utils.file_handler import resolve_safe_path, save_uploaded_file

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/candidate")
@profile_bp.route("/candidate/<int:user_id>")
@login_required
def candidate_profile(user_id: int | None = None):
    target_id = user_id or current_user.id
    user = db.session.get(User, target_id)
    if not user or user.role != "candidate":
        abort(404)
    profile = get_or_create_candidate_profile(user)
    summary = get_candidate_summary(user.id)
    return render_template("profile/candidate_profile.html", user=user, profile=profile, summary=summary)


@profile_bp.route("/evaluator")
@profile_bp.route("/evaluator/<int:user_id>")
@login_required
def evaluator_profile(user_id: int | None = None):
    target_id = user_id or current_user.id
    user = db.session.get(User, target_id)
    if not user or user.role not in ("evaluator", "org_admin", "super_admin"):
        abort(404)
    profile = user.evaluator_profile or EvaluatorProfile(user_id=user.id)
    if not profile.id:
        db.session.add(profile)
        db.session.commit()
    return render_template("profile/evaluator_profile.html", user=user, profile=profile)


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    if current_user.role == "candidate":
        profile = get_or_create_candidate_profile(current_user)
        form = CandidateProfileForm(obj=profile)
        if not form.is_submitted():
            form.full_name.data = current_user.full_name

        if form.validate_on_submit():
            current_user.full_name = form.full_name.data.strip()
            profile.headline = (form.headline.data or "").strip()
            profile.location = (form.location.data or "").strip()
            profile.phone = (form.phone.data or "").strip()
            profile.bio = (form.bio.data or "").strip()
            profile.education = (form.education.data or "").strip()
            profile.experience_years = float(form.experience_years.data or 0)
            profile.experience_summary = (form.experience_summary.data or "").strip()
            profile.github_url = (form.github_url.data or "").strip()
            profile.linkedin_url = (form.linkedin_url.data or "").strip()
            profile.portfolio_url = (form.portfolio_url.data or "").strip()
            profile.availability_status = form.availability_status.data
            profile.is_public = bool(form.is_public.data)

            if form.resume.data and getattr(form.resume.data, "filename", ""):
                meta, err = save_uploaded_file(
                    form.resume.data,
                    current_app.config["RESUME_UPLOAD_FOLDER"],
                    ALLOWED_RESUME_EXTENSIONS,
                    prefix=f"resume_u{current_user.id}",
                )
                if err:
                    flash(err, "danger")
                    return render_template("profile/edit_profile.html", form=form, mode="candidate", profile=profile)
                if meta:
                    profile.resume_path = meta["file_path"]

            if form.avatar.data and getattr(form.avatar.data, "filename", ""):
                meta, err = save_uploaded_file(
                    form.avatar.data,
                    current_app.config["AVATAR_UPLOAD_FOLDER"],
                    ALLOWED_IMAGE_EXTENSIONS,
                    prefix=f"avatar_u{current_user.id}",
                )
                if err:
                    flash(err, "danger")
                    return render_template("profile/edit_profile.html", form=form, mode="candidate", profile=profile)
                if meta:
                    current_user.avatar_path = meta["stored_filename"]

            log_activity(current_user.id, "updated_profile", "user", current_user.id, "Updated candidate profile")
            db.session.commit()
            flash("Candidate profile updated successfully.", "success")
            return redirect(url_for("profile.candidate_profile"))
        return render_template("profile/edit_profile.html", form=form, mode="candidate", profile=profile)

    profile = current_user.evaluator_profile or EvaluatorProfile(user_id=current_user.id)
    if not profile.id:
        db.session.add(profile)
        db.session.commit()

    form = EvaluatorProfileForm(obj=profile)
    orgs = Organization.query.filter_by(is_active=True).order_by(Organization.name.asc()).all()
    form.organization_id.choices = [(0, "Independent")] + [(o.id, o.name) for o in orgs]
    if not form.is_submitted():
        form.full_name.data = current_user.full_name
        form.organization_id.data = profile.organization_id or 0

    if form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        profile.title = form.title.data.strip()
        profile.specialty = form.specialty.data.strip()
        profile.years_experience = int(form.years_experience.data or 0)
        profile.organization_id = form.organization_id.data if form.organization_id.data > 0 else None
        profile.credentials_summary = (form.credentials_summary.data or "").strip()
        profile.bio = (form.bio.data or "").strip()

        if form.avatar.data and getattr(form.avatar.data, "filename", ""):
            meta, err = save_uploaded_file(
                form.avatar.data,
                current_app.config["AVATAR_UPLOAD_FOLDER"],
                ALLOWED_IMAGE_EXTENSIONS,
                prefix=f"avatar_u{current_user.id}",
            )
            if err:
                flash(err, "danger")
                return render_template("profile/edit_profile.html", form=form, mode="evaluator", profile=profile)
            if meta:
                current_user.avatar_path = meta["stored_filename"]

        log_activity(current_user.id, "updated_profile", "user", current_user.id, "Updated evaluator profile")
        db.session.commit()
        flash("Profile saved successfully.", "success")
        return redirect(url_for("profile.evaluator_profile"))
    return render_template("profile/edit_profile.html", form=form, mode="evaluator", profile=profile)


@profile_bp.route("/public/<string:username>")
def public_profile(username: str):
    """Public shareable verified skill portfolio URL."""
    user = User.query.filter_by(username=username.lower()).first_or_404()
    if user.role != "candidate":
        return render_template("profile/public_profile.html", user=user, profile=None, summary=None)
    profile = get_or_create_candidate_profile(user)
    if not profile.is_public and (not current_user.is_authenticated or current_user.id != user.id):
        abort(403)
    summary = get_candidate_summary(user.id)
    return render_template("profile/public_profile.html", user=user, profile=profile, summary=summary)


@profile_bp.route("/resume/<int:user_id>")
@login_required
def download_resume(user_id: int):
    user = db.session.get(User, user_id)
    if not user or not user.candidate_profile or not user.candidate_profile.resume_path:
        abort(404)
    safe_path = resolve_safe_path(
        current_app.config["RESUME_UPLOAD_FOLDER"], user.candidate_profile.resume_path
    )
    if not safe_path:
        abort(404)
    return send_file(safe_path, as_attachment=True)


@profile_bp.route("/avatar/<string:filename>")
def serve_avatar(filename: str):
    safe_path = resolve_safe_path(
        current_app.config["AVATAR_UPLOAD_FOLDER"],
        os.path.join(current_app.config["AVATAR_UPLOAD_FOLDER"], filename),
    )
    if not safe_path:
        return redirect(url_for("static", filename="images/default-avatar.png"))
    return send_file(safe_path)
