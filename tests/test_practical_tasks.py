"""Tests for practical project task authoring and rubric presets."""
from app.models import PracticalTask, Skill
from tests.conftest import login_as


def test_evaluator_publishes_practical_task_with_preset(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        skill_id = Skill.query.first().id

    res = client.post(
        "/tasks/create",
        data={
            "title": "Build Deterministic Rate Limiter",
            "skill_id": skill_id,
            "assessment_id": 0,
            "organization_id": 0,
            "difficulty": "Advanced",
            "max_score": 100,
            "deadline_days": 10,
            "rubric_preset": "python",
            "description": "Implement token-bucket rate limiter.",
            "instructions": "Include unit tests with pytest.",
            "deliverables": "Source zip and tests.",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200 and b"Build Deterministic Rate Limiter" in res.data
    with app.app_context():
        task = PracticalTask.query.filter_by(title="Build Deterministic Rate Limiter").first()
        assert task is not None
        assert client.get(f"/tasks/{task.id}/instructions").status_code == 200


def test_missing_task_returns_404(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/tasks/999999").status_code == 404
    assert client.get("/tasks/999999/instructions").status_code == 404
