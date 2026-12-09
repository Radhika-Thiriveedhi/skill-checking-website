"""Skill catalog and candidate skill profile routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.skill_forms import CandidateSkillForm, SkillForm
from app.models.candidate_skill import CandidateSkill
from app.models.skill import Skill
from app.models.skill_category import SkillCategory
from app.services.skill_service import (
    add_candidate_skill,
    create_skill,
    get_skill_pass_summary,
    remove_candidate_skill,
    update_skill,
)
from app.utils.constants import ROLE_CANDIDATE, ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.route_helpers import extract_skill_payload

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
        skill = create_skill(extract_skill_payload(form), actor_id=current_user.id)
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
        update_skill(skill, extract_skill_payload(form), actor_id=current_user.id)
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



@skill_bp.route("/api/list")
def api_skill_list():
    cat_id = request.args.get("category", type=int)
    query = Skill.query.filter_by(is_active=True)
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    items = query.order_by(Skill.name.asc()).all()
    return jsonify(
        {
            "count": len(items),
            "skills": [
                {
                    "id": s.id,
                    "name": s.name,
                    "slug": s.slug,
                    "difficulty": s.difficulty_level,
                    "passing_threshold": s.passing_score_threshold,
                }
                for s in items
            ],
        }
    )


@skill_bp.route("/api/categories")
def api_skill_categories():
    cats = SkillCategory.query.order_by(SkillCategory.name.asc()).all()
    return jsonify({"count": len(cats), "categories": [{"id": c.id, "name": c.name} for c in cats]})



@skill_bp.route("/<int:skill_id>/api/details")
@login_required
def skill_details_api(skill_id: int):
    """Return skill metadata alongside verification pass summary JSON."""
    skill = db.session.get(Skill, skill_id)
    if not skill:
        abort(404)
    summary = get_skill_pass_summary(skill.id)
    summary["name"] = skill.name
    summary["difficulty_level"] = skill.difficulty_level
    summary["passing_threshold"] = skill.passing_score_threshold
    return jsonify(summary)
