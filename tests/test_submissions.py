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
