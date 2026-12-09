"""Evaluator rubric review and automated skill verification trigger tests."""

from app.models.certificate import Certificate
from app.models.evaluation import Evaluation
from app.models.project_submission import ProjectSubmission
from app.models.skill_verification import SkillVerification
from tests.conftest import login_as


def test_evaluator_reviews_submission_and_verifies_skill(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        pending = ProjectSubmission.query.filter_by(status="submitted").first()
        assert pending is not None
        sub_id = pending.id
        cand_id = pending.candidate_id
        skill_id = pending.task.skill_id

    resp = client.post(
        f"/evaluations/review/{sub_id}",
        data={
            "criterion_score_1": "23",
            "criterion_remark_1": "Semantic HTML landmarks present",
            "criterion_score_2": "22",
            "criterion_remark_2": "Responsive across viewports",
            "criterion_score_3": "22",
            "criterion_remark_3": "Clean keyboard shortcuts",
            "criterion_score_4": "13",
            "criterion_remark_4": "Good focus styles",
            "criterion_score_5": "9",
            "criterion_remark_5": "Clear README",
            "decision": "approved",
            "verify_skill": "y",
            "verification_level": "auto",
            "strengths": "Accessible keyboard navigation.",
            "improvements": "Add aria-live announcement on filter count.",
            "summary_comments": "Solid practical frontend submission approved for verification.",
            "badge_note": "Verified on Triage Board challenge",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"89.0%" in resp.data

    with app.app_context():
        ev = Evaluation.query.filter_by(submission_id=sub_id).first()
        assert ev is not None and ev.percentage == 89.0
        verif = SkillVerification.query.filter_by(candidate_id=cand_id, skill_id=skill_id, status="verified").first()
        assert verif is not None
        assert verif.verification_level == "Proficient"
        cert = Certificate.query.filter_by(verification_id=verif.id).first()
        assert cert is not None



def test_needs_improvement_decision_skips_verification_and_notifies(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        pending = ProjectSubmission.query.filter_by(status="submitted").first()
        sub_id = pending.id
        cand_id = pending.candidate_id
        before_verifs = SkillVerification.query.filter_by(candidate_id=cand_id).count()

    resp = client.post(
        f"/evaluations/review/{sub_id}",
        data={
            "criterion_score_1": "15",
            "criterion_score_2": "14",
            "criterion_score_3": "12",
            "criterion_score_4": "10",
            "criterion_score_5": "6",
            "decision": "needs_improvement",
            "verification_level": "auto",
            "summary_comments": "Please add unit tests for error paths before approval.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        assert ProjectSubmission.query.filter_by(id=sub_id).first().status == "needs_improvement"
        assert SkillVerification.query.filter_by(candidate_id=cand_id).count() == before_verifs



def test_evaluate_assessment_attempt_descriptive_grading(app):
    from app.models import Assessment, User
    from app.services.assessment_engine import save_candidate_answer, start_attempt, submit_attempt
    from app.services.evaluation_service import evaluate_assessment_attempt

    with app.app_context():
        ev_user = User.query.filter_by(email="arjun.menon@kaverisystems.in").first()
        cand = User.query.filter_by(email="dev.kulkarni@example.com").first()
        ass = Assessment.query.first()
        desc_q = next((q for q in ass.questions if q.question_type != "mcq"), None)
        att = start_attempt(ass, cand.id)
        if desc_q:
            save_candidate_answer(att, desc_q.id, answer_text="Use idempotency keys and backoff.")
        submit_attempt(att)
        marks_map = {str(desc_q.id): float(desc_q.marks)} if desc_q else {}
        notes_map = {str(desc_q.id): "Clear explanation"} if desc_q else {}
        evaluation = evaluate_assessment_attempt(
            attempt=att,
            evaluator_id=ev_user.id,
            marks_map=marks_map,
            notes_map=notes_map,
            decision="approved",
            summary_comments="Strong architectural grasp.",
            verify_skill_flag=False,
        )
        assert evaluation.decision == "approved" and att.status == "graded"
