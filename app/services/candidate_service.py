"""Candidate profile, skill summary, and search services."""

from sqlalchemy import or_
from extensions import db
from app.models.assessment_assignment import AssessmentAssignment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.candidate_profile import CandidateProfile
from app.models.candidate_skill import CandidateSkill
from app.models.certificate import Certificate
from app.models.project_submission import ProjectSubmission
from app.models.skill_verification import SkillVerification
from app.models.user import User


def get_or_create_candidate_profile(user: User) -> CandidateProfile:
    """Return existing CandidateProfile or initialize a default one."""
    if user.candidate_profile:
        return user.candidate_profile
    profile = CandidateProfile(user_id=user.id)
    db.session.add(profile)
    db.session.commit()
    return profile


def search_candidates(query_text: str = "", skill_id: int | None = None, verified_only: bool = False):
    """Filter active candidate accounts by keyword, declared/verified skill, or verification flag."""
    query = User.query.filter_by(role="candidate", is_active=True)

    if query_text:
        like_term = f"%{query_text.strip()}%"
        query = query.outerjoin(CandidateProfile).filter(
            or_(
                User.full_name.ilike(like_term),
                User.username.ilike(like_term),
                User.email.ilike(like_term),
                CandidateProfile.headline.ilike(like_term),
                CandidateProfile.location.ilike(like_term),
            )
        )

    if skill_id:
        query = query.join(CandidateSkill, CandidateSkill.candidate_id == User.id).filter(
            CandidateSkill.skill_id == skill_id
        )

    if verified_only:
        query = query.join(SkillVerification, SkillVerification.candidate_id == User.id).filter(
            SkillVerification.status == "verified"
        )

    return query.distinct().order_by(User.full_name.asc()).all()


def get_candidate_summary(candidate_id: int) -> dict:
    """Aggregate comprehensive portfolio, assessment, submission, and verification stats."""
    candidate = db.session.get(User, candidate_id)
    skills = CandidateSkill.query.filter_by(candidate_id=candidate_id).all()
    attempts = (
        AssessmentAttempt.query.filter_by(candidate_id=candidate_id)
        .order_by(AssessmentAttempt.started_at.desc())
        .all()
    )
    assignments = (
        AssessmentAssignment.query.filter_by(candidate_id=candidate_id)
        .order_by(AssessmentAssignment.assigned_at.desc())
        .all()
    )
    submissions = (
        ProjectSubmission.query.filter_by(candidate_id=candidate_id)
        .order_by(ProjectSubmission.submitted_at.desc())
        .all()
    )
    verifications = (
        SkillVerification.query.filter_by(candidate_id=candidate_id, status="verified")
        .order_by(SkillVerification.verified_at.desc())
        .all()
    )
    certificates = (
        Certificate.query.filter_by(candidate_id=candidate_id, is_valid=True)
        .order_by(Certificate.issued_at.desc())
        .all()
    )

    completed_attempts = [a for a in attempts if a.status in ("submitted", "graded")]
    avg_score = (
        round(sum(a.percentage for a in completed_attempts) / len(completed_attempts), 1)
        if completed_attempts
        else 0.0
    )

    return {
        "candidate": candidate,
        "skills": skills,
        "attempts": attempts,
        "assignments": assignments,
        "submissions": submissions,
        "verifications": verifications,
        "certificates": certificates,
        "avg_assessment_score": avg_score,
        "verified_count": len(verifications),
    }



def get_verified_skill_holders(skill_id: int) -> list:
    """Return active candidates holding a verified status for skill_id."""
    return (
        User.query.join(SkillVerification, SkillVerification.candidate_id == User.id)
        .filter(
            User.role == "candidate",
            User.is_active.is_(True),
            SkillVerification.skill_id == skill_id,
            SkillVerification.status == "verified",
        )
        .distinct()
        .order_by(User.full_name.asc())
        .all()
    )



def compute_candidate_readiness_score(candidate_id: int) -> dict:
    """Compute a 0-100 readiness index combining verified skills, certificates, and graded attempts."""
    verified = SkillVerification.query.filter_by(candidate_id=candidate_id, status="verified").count()
    certs = Certificate.query.filter_by(candidate_id=candidate_id, is_valid=True).count()
    graded = AssessmentAttempt.query.filter_by(candidate_id=candidate_id, status="graded").count()
    score = min(100, verified * 25 + certs * 15 + graded * 10)
    return {
        "candidate_id": candidate_id,
        "verified_skills": verified,
        "valid_certificates": certs,
        "graded_attempts": graded,
        "readiness_score": score,
        "tier": "Verified Ready" if score >= 60 else "In Progress",
    }



def get_verified_skill_ratio(candidate_id: int) -> dict:
    """Return claimed skill count, verified count, and verification percentage for a candidate."""
    claimed = CandidateSkill.query.filter_by(candidate_id=candidate_id).count()
    verified = CandidateSkill.query.filter_by(candidate_id=candidate_id, is_verified=True).count()
    ratio = round((verified / claimed) * 100.0, 1) if claimed else 0.0
    return {"claimed": claimed, "verified": verified, "verification_ratio": ratio}
