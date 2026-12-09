"""Practical project submission, file upload, and download tests."""

import io
from app.models.practical_task import PracticalTask
from app.models.project_submission import ProjectSubmission
from tests.conftest import login_as


def test_candidate_submits_practical_project_with_file(client, app):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        task = PracticalTask.query.first()
        task_id = task.id

    resp = client.post(
        f"/submissions/submit/{task_id}",
        data={
            "task_id": task_id,
            "title": "Webhook Retry Worker v2 with Prometheus Metrics",
            "tech_stack": "Python 3.11, SQLite, pytest",
            "github_url": "https://github.com/rohan-deshmukh-dev/webhook-v2",
            "summary": "Added metrics counters, SQLite WAL mode, and deterministic unit tests for retry backoff.",
            "project_file": (io.BytesIO(b"def process_event(eid):\n    return True\n"), "worker.py"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Webhook Retry Worker v2" in resp.data
    assert b"worker.py" in resp.data

    with app.app_context():
        sub = ProjectSubmission.query.filter_by(title="Webhook Retry Worker v2 with Prometheus Metrics").first()
        assert sub is not None
        assert sub.version_number == 2
        assert len(sub.files) == 1
        file_id = sub.files[0].id

    dl = client.get(f"/submissions/download/{file_id}")
    assert dl.status_code == 200
    assert b"def process_event" in dl.data



def test_submission_blocks_disallowed_file_and_cross_candidate_download(client, app):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        from app.models import User

        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        task_id = PracticalTask.query.first().id
        existing_sub = ProjectSubmission.query.filter_by(candidate_id=rohan.id).first()
        file_id = existing_sub.files[0].id if existing_sub and existing_sub.files else None

    bad = client.post(
        f"/submissions/submit/{task_id}",
        data={
            "task_id": task_id,
            "title": "Suspicious Upload Check",
            "summary": "Testing file extension enforcement for practical uploads.",
            "project_file": (io.BytesIO(b"MZ"), "evil.exe"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert bad.status_code == 200 and b"Submit Practical Project Evidence" in bad.data
    with app.app_context():
        assert ProjectSubmission.query.filter_by(title="Suspicious Upload Check").first() is None
        from werkzeug.datastructures import FileStorage
        from app.utils.constants import ALLOWED_SUBMISSION_EXTENSIONS
        from app.utils.file_handler import save_uploaded_file

        _, err = save_uploaded_file(
            FileStorage(stream=io.BytesIO(b"MZ"), filename="evil.exe"),
            app.config["SUBMISSION_UPLOAD_FOLDER"],
            ALLOWED_SUBMISSION_EXTENSIONS,
        )
        assert err is not None and "Unsupported file type" in err

    if file_id:
        login_as(client, "ananya.iyer@example.com", "Candidate@123")
        assert client.get(f"/submissions/download/{file_id}").status_code == 403



def test_candidate_can_edit_own_submission_metadata(client, app):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        from app.models import User

        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        sub = ProjectSubmission.query.filter_by(candidate_id=rohan.id).first()
        sub_id = sub.id
        task_id = sub.task_id

    edit_res = client.post(
        f"/submissions/{sub_id}/edit",
        data={
            "task_id": task_id,
            "title": "Updated Submission Craft Title",
            "tech_stack": "Python, Flask, pytest",
            "github_url": "https://github.com/rohan/updated",
            "live_demo_url": "",
            "summary": "Refined submission notes with architectural clarity and full test coverage.",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200 and b"Updated Submission Craft Title" in edit_res.data
