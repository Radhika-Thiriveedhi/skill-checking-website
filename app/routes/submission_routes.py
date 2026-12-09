"""Practical project submission, version history, and file download routes."""

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.submission_forms import ProjectSubmissionForm
from app.models.practical_task import PracticalTask
from app.models.project_submission import ProjectSubmission
from app.models.submission_file import SubmissionFile
from app.services.submission_service import create_project_submission, update_project_submission
from app.utils.file_handler import resolve_safe_path

submission_bp = Blueprint("submissions", __name__, url_prefix="/submissions")


@submission_bp.route("/")
@login_required
def submission_list():
    if current_user.role == "candidate":
        submissions = ProjectSubmission.query.filter_by(candidate_id=current_user.id).order_by(
            ProjectSubmission.submitted_at.desc()
        ).all()
    else:
        submissions = ProjectSubmission.query.order_by(ProjectSubmission.submitted_at.desc()).all()
    return render_template("submissions/submission_list.html", submissions=submissions)


@submission_bp.route("/submit", methods=["GET", "POST"])
@submission_bp.route("/submit/<int:task_id>", methods=["GET", "POST"])
@login_required
def submit_project(task_id: int | None = None):
    form = ProjectSubmissionForm()
    tasks = PracticalTask.query.filter_by(is_active=True).order_by(PracticalTask.title.asc()).all()
    form.task_id.choices = [(t.id, f"{t.title} ({t.skill.name})") for t in tasks]

    if not form.is_submitted() and task_id:
        form.task_id.data = task_id

    if form.validate_on_submit():
        files = request.files.getlist("project_file")
        submission, err = create_project_submission(
            candidate_id=current_user.id,
            form_data={
                "task_id": form.task_id.data,
                "title": form.title.data,
                "tech_stack": form.tech_stack.data,
                "github_url": form.github_url.data,
                "live_demo_url": form.live_demo_url.data,
                "summary": form.summary.data,
            },
            uploaded_files=files,
        )
        if err:
            flash(err, "danger")
        else:
            flash(f"Project submission v{submission.version_number} received for review!", "success")
            return redirect(url_for("submissions.submission_details", submission_id=submission.id))

    selected_task = db.session.get(PracticalTask, task_id or form.task_id.data) if (task_id or form.task_id.data) else None
    return render_template("submissions/submit_project.html", form=form, selected_task=selected_task)


@submission_bp.route("/<int:submission_id>")
@login_required
def submission_details(submission_id: int):
    submission = db.session.get(ProjectSubmission, submission_id)
    if not submission:
        abort(404)
    if current_user.role == "candidate" and submission.candidate_id != current_user.id:
        abort(403)
    return render_template("submissions/submission_details.html", submission=submission)


@submission_bp.route("/<int:submission_id>/edit", methods=["GET", "POST"])
@login_required
def edit_submission(submission_id: int):
    submission = db.session.get(ProjectSubmission, submission_id)
    if not submission:
        abort(404)
    if submission.candidate_id != current_user.id and current_user.role != "super_admin":
        abort(403)

    form = ProjectSubmissionForm(obj=submission)
    tasks = PracticalTask.query.filter_by(is_active=True).order_by(PracticalTask.title.asc()).all()
    form.task_id.choices = [(t.id, t.title) for t in tasks]

    if form.validate_on_submit():
        files = request.files.getlist("project_file")
        _, err = update_project_submission(
            submission,
            {
                "title": form.title.data,
                "tech_stack": form.tech_stack.data,
                "github_url": form.github_url.data,
                "live_demo_url": form.live_demo_url.data,
                "summary": form.summary.data,
            },
            uploaded_files=files,
        )
        if err:
            flash(err, "danger")
        else:
            flash("Submission updated.", "success")
            return redirect(url_for("submissions.submission_details", submission_id=submission.id))
    return render_template("submissions/edit_submission.html", form=form, submission=submission)


@submission_bp.route("/history")
@login_required
def submission_history():
    if current_user.role == "candidate":
        submissions = ProjectSubmission.query.filter_by(candidate_id=current_user.id).order_by(
            ProjectSubmission.submitted_at.desc()
        ).all()
    else:
        submissions = ProjectSubmission.query.order_by(ProjectSubmission.submitted_at.desc()).all()
    return render_template("submissions/submission_history.html", submissions=submissions)


@submission_bp.route("/download/<int:file_id>")
@login_required
def download_file(file_id: int):
    file_rec = db.session.get(SubmissionFile, file_id)
    if not file_rec:
        abort(404)
    if current_user.role == "candidate" and file_rec.submission.candidate_id != current_user.id:
        abort(403)
    safe_path = resolve_safe_path(current_app.config["SUBMISSION_UPLOAD_FOLDER"], file_rec.file_path)
    if not safe_path:
        abort(404)
    return send_file(safe_path, as_attachment=True, download_name=file_rec.original_filename)
