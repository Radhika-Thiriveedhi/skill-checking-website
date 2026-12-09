"""Assessment creation, question authoring, and preview tests."""

from app.models.assessment import Assessment
from app.models.skill import Skill
from tests.conftest import login_as


def test_evaluator_creates_assessment_and_questions(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        skill = Skill.query.filter_by(slug="python").first()
        skill_id = skill.id

    resp = client.post(
        "/assessments/create",
        data={
            "title": "Async Python Concurrency Check",
            "skill_id": skill_id,
            "organization_id": 0,
            "difficulty": "Advanced",
            "duration_minutes": 30,
            "total_marks": 20,
            "passing_marks": 12,
            "description": "Evaluates asyncio tasks and event loop safety.",
            "instructions": "Answer carefully.",
            "is_published": "y",
            "allow_retake": "y",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    with app.app_context():
        ass = Assessment.query.filter_by(title="Async Python Concurrency Check").first()
        assert ass is not None
        ass_id = ass.id

    q_resp = client.post(
        f"/assessments/{ass_id}/questions/add",
        data={
            "question_type": "mcq",
            "section_title": "Event Loop",
            "prompt": "Which function awaits multiple coroutines concurrently in asyncio?",
            "marks": 20,
            "option_a": "asyncio.gather()",
            "option_b": "time.sleep()",
            "option_c": "os.wait()",
            "option_d": "sys.exit()",
            "correct_option": "A",
        },
        follow_redirects=True,
    )
    assert q_resp.status_code == 200
    assert b"asyncio.gather()" in q_resp.data
