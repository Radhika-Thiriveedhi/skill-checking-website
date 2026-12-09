from flask import flash
"""Shared form payload extractors and role-scoped ORM query helpers."""


def extract_assessment_payload(form) -> dict:
    return {
        "title": form.title.data,
        "skill_id": form.skill_id.data,
        "organization_id": form.organization_id.data,
        "difficulty": form.difficulty.data,
        "duration_minutes": form.duration_minutes.data,
        "total_marks": form.total_marks.data,
        "passing_marks": form.passing_marks.data,
        "description": form.description.data,
        "instructions": form.instructions.data,
        "is_published": form.is_published.data,
        "allow_retake": form.allow_retake.data,
    }


def extract_organization_payload(form) -> dict:
    return {
        "name": form.name.data,
        "industry": form.industry.data,
        "location": form.location.data,
        "website": form.website.data,
        "contact_email": form.contact_email.data,
        "description": form.description.data,
    }


def extract_question_payload(form) -> dict:
    return {
        "question_type": form.question_type.data,
        "section_title": form.section_title.data,
        "prompt": form.prompt.data,
        "code_context": form.code_context.data,
        "marks": form.marks.data,
        "option_a": form.option_a.data,
        "option_b": form.option_b.data,
        "option_c": form.option_c.data,
        "option_d": form.option_d.data,
        "correct_option": form.correct_option.data,
        "expected_keywords": form.expected_keywords.data,
        "explanation": form.explanation.data,
    }


def extract_skill_payload(form) -> dict:
    return {
        "category_id": form.category_id.data,
        "name": form.name.data,
        "difficulty_level": form.difficulty_level.data,
        "passing_score_threshold": form.passing_score_threshold.data,
        "description": form.description.data,
    }


def extract_submission_payload(form, include_task: bool = False) -> dict:
    payload = {
        "title": form.title.data,
        "tech_stack": form.tech_stack.data,
        "github_url": form.github_url.data,
        "live_demo_url": form.live_demo_url.data,
        "summary": form.summary.data,
    }
    if include_task:
        payload["task_id"] = form.task_id.data
    return payload



def flash_form_errors(form, category: str = "danger") -> None:
    """Flash every WTForms validation message so rejected uploads give explicit UI feedback."""
    for _, errors in form.errors.items():
        for err in errors:
            flash(err, category)
