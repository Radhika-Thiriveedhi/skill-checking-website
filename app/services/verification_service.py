"""Skill verification issuance, lookup, and revocation services."""

from extensions import db
from app.models.candidate_skill import CandidateSkill
from app.models.skill import Skill
from app.models.skill_verification import SkillVerification
from app.services.notification_service import create_notification, log_activity
from app.utils.scoring_helpers import determine_badge_title, determine_verification_level
from app.utils.token_generator import generate_verification_code


def verify_candidate_skill(
    candidate_id: int,
    skill_id: int,
    evaluator_id: int,
    score_achieved: float,
    organization_id: int | None = None,
    assessment_attempt_id: int | None = None,
    evaluation_id: int | None = None,
    level_override: str | None = None,
    notes: str = "",
) -> SkillVerification:
    """Create or upgrade an official SkillVerification record for a candidate."""
    skill = db.session.get(Skill, skill_id)
    level = (
        level_override
        if level_override and level_override != "auto"
        else determine_verification_level(score_achieved)
    )
    badge = determine_badge_title(skill.name if skill else "Practical Skill", level)
    code = generate_verification_code(skill.slug if skill else "SKL")

    verification = SkillVerification(
        candidate_id=candidate_id,
        skill_id=skill_id,
        evaluator_id=evaluator_id,
        organization_id=organization_id,
        assessment_attempt_id=assessment_attempt_id,
        evaluation_id=evaluation_id,
        verification_level=level,
        badge_title=badge,
        score_achieved=round(float(score_achieved), 1),
        status="verified",
        verification_code=code,
        notes=notes.strip(),
    )
    db.session.add(verification)
    db.session.flush()

    candidate_skill = CandidateSkill.query.filter_by(
        candidate_id=candidate_id, skill_id=skill_id
    ).first()
    if candidate_skill:
        candidate_skill.is_verified = True
        candidate_skill.verified_level = level
    else:
        db.session.add(
            CandidateSkill(
                candidate_id=candidate_id,
                skill_id=skill_id,
                self_rating=level,
                is_verified=True,
                verified_level=level,
                evidence_note="Verified through SkillProof evaluation",
            )
        )

    create_notification(
        user_id=candidate_id,
        title=f"Skill Verified: {skill.name if skill else 'Skill'}",
        message=f"Earned {badge} (Score: {round(float(score_achieved), 1)}%). Code: {code}.",
        category="verification",
        link_url=f"/verification/skill/{verification.id}",
    )
    log_activity(
        evaluator_id,
        "verified_skill",
        "skill_verification",
        verification.id,
        f"Verified {skill.name if skill else skill_id} for candidate #{candidate_id} ({level})",
    )
    db.session.commit()
    return verification


def revoke_verification(verification_id: int, actor_id: int, reason: str = "") -> bool:
    """Revoke an existing skill verification."""
    record = db.session.get(SkillVerification, verification_id)
    if not record:
        return False
    record.status = "revoked"
    if reason:
        record.notes = f"{record.notes}\nRevoked: {reason}".strip()

    for cert in record.certificates:
        cert.is_valid = False

    other_active = SkillVerification.query.filter(
        SkillVerification.candidate_id == record.candidate_id,
        SkillVerification.skill_id == record.skill_id,
        SkillVerification.status == "verified",
        SkillVerification.id != record.id,
    ).first()
    if not other_active:
        cs = CandidateSkill.query.filter_by(
            candidate_id=record.candidate_id, skill_id=record.skill_id
        ).first()
        if cs:
            cs.is_verified = False
            cs.verified_level = None

    log_activity(actor_id, "revoked_verification", "skill_verification", record.id, reason or "Revoked")
    db.session.commit()
    return True



def get_verification_tier_distribution() -> dict:
    """Return counts of active verifications grouped by tier."""
    from app.utils.constants import VERIFICATION_LEVELS

    return {
        tier: SkillVerification.query.filter_by(status="verified", verification_level=tier).count()
        for tier in VERIFICATION_LEVELS
    }



def summarize_candidate_timeline(candidate_id: int) -> list[dict]:
    """Return newest-first verification timeline items with skill and score metadata."""
    rows = (
        SkillVerification.query.filter_by(candidate_id=candidate_id)
        .order_by(SkillVerification.verified_at.desc())
        .all()
    )
    return [
        {
            "verification_code": row.verification_code,
            "skill": row.skill.name if row.skill else "",
            "level": row.verification_level,
            "status": row.status,
            "score": round(float(row.score_achieved or 0.0), 1),
        }
        for row in rows
    ]
