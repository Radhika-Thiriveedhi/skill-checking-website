"""Skill catalog and candidate skill profile routes."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.skill_forms import CandidateSkillForm, SkillForm
from app.models.candidate_skill import CandidateSkill
from app.models.skill import Skill
from app.models.skill_category import SkillCategory
from app.services.skill_service import (
    add_candidate_skill,
    create_skill,
    remove_candidate_skill,
    update_skill,
)
from app.utils.constants import ROLE_CANDIDATE, ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required

skill_bp = Blueprint("skills", __name__, url_prefix="/skills")


@skill_bp.route("/")
def skill_list():
    category_id = request.args.get("category", type=int)
    categories = SkillCategory.query.order_by(SkillCategory.name.asc()).all()
    query = Skill.query.filter_by(is_active=True)
    if category_id:
        query = query.filter_by(category_id=category_id)
    skills = query.order_by(Skill.name.asc()).all()
    return render_template(
        "skills/skill_list.html",
        skills=skills,
        categories=categories,
        active_category=category_id,
    )


@skill_bp.route("/add", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def add_skill():
    form = SkillForm()
    categories = SkillCategory.query.order_by(SkillCategory.name.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        skill = create_skill(
            {
                "category_id": form.category_id.data,
                "name": form.name.data,
                "difficulty_level": form.difficulty_level.data,
                "passing_score_threshold": form.passing_score_threshold.data,
                "description": form.description.data,
            },
            actor_id=current_user.id,
        )
        flash(f"Skill '{skill.name}' added to catalog.", "success")
        return redirect(url_for("skills.skill_details", skill_id=skill.id))
    return render_template("skills/add_skill.html", form=form)


@skill_bp.route("/<int:skill_id>/edit", methods=["GET", "POST"])
@role_required(ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def edit_skill(skill_id: int):
    skill = db.session.get(Skill, skill_id)
    if not skill:
        abort(404)
    form = SkillForm(obj=skill)
    categories = SkillCategory.query.order_by(SkillCategory.name.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        update_skill(
            skill,
            {
                "category_id": form.category_id.data,
                "name": form.name.data,
                "difficulty_level": form.difficulty_level.data,
                "passing_score_threshold": form.passing_score_threshold.data,
                "description": form.description.data,
            },
            actor_id=current_user.id,
        )
        flash("Skill updated.", "success")
        return redirect(url_for("skills.skill_details", skill_id=skill.id))
    return render_template("skills/edit_skill.html", form=form, skill=skill)


@skill_bp.route("/<int:skill_id>")
def skill_details(skill_id: int):
    skill = db.session.get(Skill, skill_id)
    if not skill:
        abort(404)
    return render_template("skills/skill_details.html", skill=skill)


@skill_bp.route("/candidate", methods=["GET", "POST"])
@role_required(ROLE_CANDIDATE)
def candidate_skills():
    form = CandidateSkillForm()
    skills = Skill.query.filter_by(is_active=True).order_by(Skill.name.asc()).all()
    form.skill_id.choices = [(s.id, f"{s.name} ({s.category.name})") for s in skills]

    if form.validate_on_submit():
        add_candidate_skill(
            current_user.id,
            {
                "skill_id": form.skill_id.data,
                "self_rating": form.self_rating.data,
                "years_used": form.years_used.data,
                "evidence_note": form.evidence_note.data,
            },
        )
        flash("Skill added to your portfolio.", "success")
        return redirect(url_for("skills.candidate_skills"))

    my_skills = CandidateSkill.query.filter_by(candidate_id=current_user.id).all()
    return render_template("skills/candidate_skills.html", form=form, my_skills=my_skills)


@skill_bp.route("/candidate/<int:cs_id>/remove", methods=["POST"])
@role_required(ROLE_CANDIDATE)
def remove_my_skill(cs_id: int):
    if remove_candidate_skill(current_user.id, cs_id):
        flash("Removed skill from profile.", "info")
    return redirect(url_for("skills.candidate_skills"))
