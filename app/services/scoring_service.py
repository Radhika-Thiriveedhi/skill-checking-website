"""Automated objective scoring and subjective grading helpers."""

from extensions import db
from app.models.assessment_attempt import AssessmentAttempt
from app.models.candidate_answer import CandidateAnswer
from app.utils.scoring_helpers import calculate_percentage
from app.utils.validators import validate_score_bounds


def score_attempt(attempt: AssessmentAttempt) -> AssessmentAttempt:
    """Compute objective, subjective, and overall percentage scores for an attempt."""
    questions = attempt.assessment.questions
    max_score = float(sum(q.marks for q in questions)) if questions else float(attempt.assessment.total_marks or 100)

    objective_total = 0.0
    subjective_total = 0.0
    has_subjective = False

    answers_by_qid = {ans.question_id: ans for ans in attempt.answers}

    for question in questions:
        ans = answers_by_qid.get(question.id)
        if question.question_type == "mcq":
            if ans and ans.selected_option_id:
                correct = question.correct_option
                if correct and ans.selected_option_id == correct.id:
                    ans.is_correct = True
                    ans.marks_awarded = float(question.marks)
                else:
                    ans.is_correct = False
                    ans.marks_awarded = 0.0
                objective_total += ans.marks_awarded
            elif ans:
                ans.is_correct = False
                ans.marks_awarded = 0.0
        else:
            has_subjective = True
            if ans:
                # If already manually graded, keep marks; otherwise evaluate keyword hint baseline if zero
                subjective_total += float(ans.marks_awarded or 0.0)

    attempt.objective_score = round(objective_total, 2)
    attempt.subjective_score = round(subjective_total, 2)
    attempt.total_score = round(objective_total + subjective_total, 2)
    attempt.max_score = max_score
    attempt.percentage = calculate_percentage(attempt.total_score, max_score)

    passing_marks = float(attempt.assessment.passing_marks or 60)
    attempt.passed = attempt.total_score >= passing_marks
    attempt.status = "submitted" if has_subjective and attempt.status != "graded" else "graded"
    db.session.commit()
    return attempt


def grade_descriptive_answers(attempt: AssessmentAttempt, marks_map: dict, notes_map: dict) -> AssessmentAttempt:
    """Apply evaluator-assigned marks to descriptive/code questions inside an attempt."""
    for answer in attempt.answers:
        if answer.question and answer.question.question_type != "mcq":
            qid_str = str(answer.question_id)
            if qid_str in marks_map:
                awarded = validate_score_bounds(marks_map[qid_str], answer.question.marks)
                answer.marks_awarded = awarded
            if qid_str in notes_map:
                answer.evaluator_note = notes_map[qid_str].strip()

    attempt.status = "graded"
    return score_attempt(attempt)
