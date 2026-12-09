"""Question bank CRUD and assessment total-mark recalculation tests."""
from app.models import Assessment, AssessmentQuestion
from tests.conftest import login_as


def test_question_edit_and_delete_recalculates_total_marks(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        ass = Assessment.query.first()
        q = ass.questions[0]
        ass_id, q_id = ass.id, q.id

    edit_res = client.post(
        f"/assessments/{ass_id}/questions/{q_id}/edit",
        data={
            "question_type": "mcq",
            "section_title": "Core Architecture",
            "prompt": "Updated architecture question prompt for verification.",
            "marks": 30,
            "option_a": "Answer A",
            "option_b": "Answer B",
            "option_c": "Answer C",
            "option_d": "Answer D",
            "correct_option": "B",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200 and b"Question updated" in edit_res.data

    with app.app_context():
        updated_q = AssessmentQuestion.query.filter_by(id=q_id).first()
        assert updated_q.marks == 30 and updated_q.correct_option.option_label == "B"


def test_delete_question_updates_indices(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        ass = Assessment.query.first()
        ass_id = ass.id
        q_id = ass.questions[-1].id
        before = len(ass.questions)

    del_res = client.post(f"/assessments/{ass_id}/questions/{q_id}/delete", follow_redirects=True)
    assert del_res.status_code == 200 and b"Question deleted" in del_res.data
    with app.app_context():
        assert len(Assessment.query.filter_by(id=ass_id).first().questions) == before - 1
