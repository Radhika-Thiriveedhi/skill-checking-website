"""Practical real-world task catalog and creation routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.assessment_forms import PracticalTaskForm
from app.models.assessment import Assessment
from app.models.organization import Organization
from app.models.practical_task import PracticalTask
from app.models.skill import Skill
from app.services.assessment_service import create_practical_task
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required

task_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


@task_bp.route("/")
@login_required
def task_list():
    tasks = PracticalTask.query.filter_by(is_active=True).order_by(PracticalTask.created_at.desc()).all()
    return render_template("practical_tasks/task_list.html", tasks=tasks)


@task_bp.route("/create", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def create_task():
    form = PracticalTaskForm()
    skills = Skill.query.filter_by(is_active=True).order_by(Skill.name.asc()).all()
    assessments = Assessment.query.order_by(Assessment.title.asc()).all()
    orgs = Organization.query.filter_by(is_active=True).order_by(Organization.name.asc()).all()

    form.skill_id.choices = [(s.id, s.name) for s in skills]
    form.assessment_id.choices = [(0, "Standalone Practical Task")] + [(a.id, a.title) for a in assessments]
    form.organization_id.choices = [(0, "Platform-Wide")] + [(o.id, o.name) for o in orgs]

    if form.validate_on_submit():
        task = create_practical_task(
            {
                "title": form.title.data,
                "skill_id": form.skill_id.data,
                "assessment_id": form.assessment_id.data,
                "organization_id": form.organization_id.data,
                "difficulty": form.difficulty.data,
                "max_score": form.max_score.data,
                "deadline_days": form.deadline_days.data,
                "rubric_preset": form.rubric_preset.data,
                "description": form.description.data,
                "instructions": form.instructions.data,
                "deliverables": form.deliverables.data,
            },
            creator_id=current_user.id,
        )
        flash(f"Practical task '{task.title}' published.", "success")
        return redirect(url_for("tasks.task_details", task_id=task.id))
    return render_template("practical_tasks/create_task.html", form=form)


@task_bp.route("/<int:task_id>")
@login_required
def task_details(task_id: int):
    task = db.session.get(PracticalTask, task_id)
    if not task:
        abort(404)
    return render_template("practical_tasks/task_details.html", task=task)


@task_bp.route("/<int:task_id>/instructions")
@login_required
def task_instructions(task_id: int):
    task = db.session.get(PracticalTask, task_id)
    if not task:
        abort(404)
    return render_template("practical_tasks/task_instructions.html", task=task)



@task_bp.route("/api/catalog")
@login_required
def task_catalog_api():
    """Return active practical challenge tasks for API consumers."""
    tasks = PracticalTask.query.filter_by(is_active=True).order_by(PracticalTask.title.asc()).all()
    return jsonify(
        {
            "count": len(tasks),
            "tasks": [
                {
                    "id": t.id,
                    "title": t.title,
                    "difficulty": t.difficulty,
                    "skill": t.skill.name if t.skill else None,
                    "estimated_hours": t.estimated_hours,
                    "submission_type": t.submission_type,
                }
                for t in tasks
            ],
        }
    )
