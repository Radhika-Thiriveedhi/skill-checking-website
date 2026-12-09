"""Question bank and section management services."""

from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_option import AssessmentOption
from app.models.assessment_question import AssessmentQuestion
from app.models.assessment_section import AssessmentSection


def _get_or_create_section(assessment: Assessment, section_title: str | None) -> AssessmentSection | None:
    if not section_title or not section_title.strip():
        return None
    title = section_title.strip()
    existing = AssessmentSection.query.filter_by(assessment_id=assessment.id, title=title).first()
    if existing:
        return existing
    next_order = len(assessment.sections) + 1
    section = AssessmentSection(
        assessment_id=assessment.id,
        title=title,
        order_index=next_order,
    )
    db.session.add(section)
    db.session.flush()
    return section


def add_question_to_assessment(assessment: Assessment, form_data: dict) -> AssessmentQuestion:
    """Create a question (and MCQ options if objective) attached to an assessment."""
    section = _get_or_create_section(assessment, form_data.get("section_title"))
    next_order = len(assessment.questions) + 1
    q_type = form_data.get("question_type", "mcq")

    question = AssessmentQuestion(
        assessment_id=assessment.id,
        section_id=section.id if section else None,
        skill_id=assessment.skill_id,
        question_type=q_type,
        prompt=(form_data["prompt"] or "").strip(),
        code_context=(form_data.get("code_context") or "").strip(),
        explanation=(form_data.get("explanation") or "").strip(),
        marks=int(form_data.get("marks") or 10),
        order_index=next_order,
        expected_keywords=(form_data.get("expected_keywords") or "").strip(),
    )
    db.session.add(question)
    db.session.flush()

    if q_type == "mcq":
        correct_label = (form_data.get("correct_option") or "A").upper()
        option_pairs = [
            ("A", form_data.get("option_a", "")),
            ("B", form_data.get("option_b", "")),
            ("C", form_data.get("option_c", "")),
            ("D", form_data.get("option_d", "")),
        ]
        order = 1
        for label, text in option_pairs:
            if text and text.strip():
                opt = AssessmentOption(
                    question_id=question.id,
                    option_label=label,
                    option_text=text.strip(),
                    is_correct=(label == correct_label),
                    order_index=order,
                )
                db.session.add(opt)
                order += 1

    db.session.flush()
    assessment.total_marks = sum(q.marks for q in assessment.questions) or assessment.total_marks
    db.session.commit()
    return question


def update_question(question: AssessmentQuestion, form_data: dict) -> AssessmentQuestion:
    """Update an existing question and refresh MCQ choices if objective."""
    section = _get_or_create_section(question.assessment, form_data.get("section_title"))
    question.section_id = section.id if section else None
    question.question_type = form_data.get("question_type", question.question_type)
    question.prompt = (form_data["prompt"] or "").strip()
    question.code_context = (form_data.get("code_context") or "").strip()
    question.explanation = (form_data.get("explanation") or "").strip()
    question.marks = int(form_data.get("marks") or question.marks)
    question.expected_keywords = (form_data.get("expected_keywords") or "").strip()

    if question.question_type == "mcq":
        AssessmentOption.query.filter_by(question_id=question.id).delete()
        correct_label = (form_data.get("correct_option") or "A").upper()
        option_pairs = [
            ("A", form_data.get("option_a", "")),
            ("B", form_data.get("option_b", "")),
            ("C", form_data.get("option_c", "")),
            ("D", form_data.get("option_d", "")),
        ]
        order = 1
        for label, text in option_pairs:
            if text and text.strip():
                db.session.add(
                    AssessmentOption(
                        question_id=question.id,
                        option_label=label,
                        option_text=text.strip(),
                        is_correct=(label == correct_label),
                        order_index=order,
                    )
                )
                order += 1

    db.session.flush()
    question.assessment.total_marks = sum(q.marks for q in question.assessment.questions)
    db.session.commit()
    return question


def delete_question(question: AssessmentQuestion) -> None:
    """Remove a question and recalculate assessment total marks."""
    assessment = question.assessment
    db.session.delete(question)
    db.session.flush()
    for idx, q in enumerate(assessment.questions, start=1):
        q.order_index = idx
    if assessment.questions:
        assessment.total_marks = sum(q.marks for q in assessment.questions)
    db.session.commit()
