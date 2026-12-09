"""Practical project submission creation, versioning, and file management."""

from flask import current_app
from extensions import db
from app.models.practical_task import PracticalTask
from app.models.project_submission import ProjectSubmission
from app.models.submission_file import SubmissionFile
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import ALLOWED_SUBMISSION_EXTENSIONS
from app.utils.file_handler import save_uploaded_file


def create_project_submission(
    candidate_id: int,
    form_data: dict,
    uploaded_files: list | None = None,
) -> tuple[ProjectSubmission | None, str | None]:
    """Create a versioned project submission and attach any uploaded evidence files."""
    task_id = int(form_data["task_id"])
    task = db.session.get(PracticalTask, task_id)
    if not task:
        return None, "Selected practical task was not found."

    prior_versions = ProjectSubmission.query.filter_by(task_id=task_id, candidate_id=candidate_id).count()

    submission = ProjectSubmission(
        task_id=task_id,
        candidate_id=candidate_id,
        version_number=prior_versions + 1,
        title=(form_data["title"] or "").strip(),
        summary=(form_data["summary"] or "").strip(),
        github_url=(form_data.get("github_url") or "").strip(),
        live_demo_url=(form_data.get("live_demo_url") or "").strip(),
        tech_stack=(form_data.get("tech_stack") or "").strip(),
        status="submitted",
    )
    db.session.add(submission)
    db.session.flush()

    upload_dir = current_app.config["SUBMISSION_UPLOAD_FOLDER"]
    for file_storage in uploaded_files or []:
        if file_storage and getattr(file_storage, "filename", ""):
            meta, err = save_uploaded_file(
                file_storage,
                upload_dir,
                ALLOWED_SUBMISSION_EXTENSIONS,
                prefix=f"sub{submission.id}",
            )
            if err:
                db.session.rollback()
                return None, err
            if meta:
                db.session.add(
                    SubmissionFile(
                        submission_id=submission.id,
                        original_filename=meta["original_filename"],
                        stored_filename=meta["stored_filename"],
                        file_path=meta["file_path"],
                        file_size=meta["file_size"],
                        file_type=meta["file_type"],
                    )
                )

    if task.created_by and task.created_by != candidate_id:
        create_notification(
            user_id=task.created_by,
            title=f"New Practical Submission (v{submission.version_number})",
            message=f"{submission.title} is ready for rubric review.",
            category="submission",
            link_url=f"/evaluations/review/{submission.id}",
        )

    log_activity(
        candidate_id,
        "submitted_project",
        "project_submission",
        submission.id,
        f"Submitted v{submission.version_number} for {task.title}",
    )
    db.session.commit()
    return submission, None


def update_project_submission(
    submission: ProjectSubmission,
    form_data: dict,
    uploaded_files: list | None = None,
) -> tuple[ProjectSubmission | None, str | None]:
    """Update submission details and attach additional evidence files."""
    submission.title = (form_data["title"] or "").strip()
    submission.summary = (form_data["summary"] or "").strip()
    submission.github_url = (form_data.get("github_url") or "").strip()
    submission.live_demo_url = (form_data.get("live_demo_url") or "").strip()
    submission.tech_stack = (form_data.get("tech_stack") or "").strip()
    if submission.status == "needs_improvement":
        submission.status = "submitted"

    upload_dir = current_app.config["SUBMISSION_UPLOAD_FOLDER"]
    for file_storage in uploaded_files or []:
        if file_storage and getattr(file_storage, "filename", ""):
            meta, err = save_uploaded_file(
                file_storage,
                upload_dir,
                ALLOWED_SUBMISSION_EXTENSIONS,
                prefix=f"sub{submission.id}",
            )
            if err:
                db.session.rollback()
                return None, err
            if meta:
                db.session.add(
                    SubmissionFile(
                        submission_id=submission.id,
                        original_filename=meta["original_filename"],
                        stored_filename=meta["stored_filename"],
                        file_path=meta["file_path"],
                        file_size=meta["file_size"],
                        file_type=meta["file_type"],
                    )
                )

    log_activity(
        submission.candidate_id,
        "updated_project_submission",
        "project_submission",
        submission.id,
        submission.title,
    )
    db.session.commit()
    return submission, None
