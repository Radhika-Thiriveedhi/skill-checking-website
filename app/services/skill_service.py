"""Skill catalog and candidate skill registration services."""

from extensions import db
from app.models.candidate_skill import CandidateSkill
from app.models.skill import Skill
from app.models.skill_verification import SkillVerification
from app.services.notification_service import log_activity
from app.utils.validators import unique_slug


def create_skill(form_data: dict, actor_id: int) -> Skill:
    """Create a new platform skill under a category."""
    skill = Skill(
        category_id=int(form_data["category_id"]),
        name=form_data["name"].strip(),
        slug=unique_slug(Skill, form_data["name"]),
        difficulty_level=form_data.get("difficulty_level", "Intermediate"),
        passing_score_threshold=int(form_data.get("passing_score_threshold", 70)),
        description=(form_data.get("description") or "").strip(),
    )
    db.session.add(skill)
    db.session.flush()
    log_activity(actor_id, "created_skill", "skill", skill.id, f"Added skill {skill.name}")
    db.session.commit()
    return skill


def update_skill(skill: Skill, form_data: dict, actor_id: int) -> Skill:
    """Update an existing skill record."""
    skill.category_id = int(form_data["category_id"])
    skill.name = (form_data["name"] or "").strip()
    skill.difficulty_level = form_data.get("difficulty_level", skill.difficulty_level)
    skill.passing_score_threshold = int(form_data.get("passing_score_threshold", skill.passing_score_threshold))
    skill.description = (form_data.get("description") or "").strip()
    log_activity(actor_id, "updated_skill", "skill", skill.id, f"Updated skill {skill.name}")
    db.session.commit()
    return skill


def add_candidate_skill(candidate_id: int, form_data: dict) -> CandidateSkill:
    """Add or update a declared skill on a candidate's profile."""
    skill_id = int(form_data["skill_id"])
    existing = CandidateSkill.query.filter_by(candidate_id=candidate_id, skill_id=skill_id).first()
    verified = SkillVerification.query.filter_by(
        candidate_id=candidate_id, skill_id=skill_id, status="verified"
    ).first()

    if existing:
        existing.self_rating = form_data.get("self_rating", existing.self_rating)
        existing.years_used = float(form_data.get("years_used") or existing.years_used)
        existing.evidence_note = (form_data.get("evidence_note") or "").strip()
        if verified:
            existing.is_verified = True
            existing.verified_level = verified.verification_level
        record = existing
    else:
        record = CandidateSkill(
            candidate_id=candidate_id,
            skill_id=skill_id,
            self_rating=form_data.get("self_rating", "Intermediate"),
            years_used=float(form_data.get("years_used") or 1.0),
            evidence_note=(form_data.get("evidence_note") or "").strip(),
            is_verified=bool(verified),
            verified_level=verified.verification_level if verified else None,
        )
        db.session.add(record)

    db.session.commit()
    return record


def remove_candidate_skill(candidate_id: int, candidate_skill_id: int) -> bool:
    """Delete a candidate's unverified declared skill entry."""
    item = CandidateSkill.query.filter_by(id=candidate_skill_id, candidate_id=candidate_id).first()
    if not item:
        return False
    db.session.delete(item)
    db.session.commit()
    return True



def get_skill_pass_summary(skill_id: int) -> dict:
    """Summarize verified awards and mean achieved score for a catalog skill."""
    verified_rows = SkillVerification.query.filter_by(skill_id=skill_id, status="verified").all()
    if not verified_rows:
        return {"skill_id": skill_id, "verified_count": 0, "average_score": 0.0}
    avg = round(sum(float(v.score_achieved or 0.0) for v in verified_rows) / len(verified_rows), 1)
    levels = sorted({v.verification_level for v in verified_rows if v.verification_level})
    return {"skill_id": skill_id, "verified_count": len(verified_rows), "average_score": avg, "levels": levels}
