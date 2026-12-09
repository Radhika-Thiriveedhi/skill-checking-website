"""Organization management and membership services."""

from extensions import db
from app.models.assessment import Assessment
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.skill_verification import SkillVerification
from app.services.notification_service import create_notification, log_activity
from app.utils.validators import unique_slug


def create_organization(form_data: dict, creator_id: int) -> Organization:
    """Create a new organization and enroll creator as admin member."""
    org = Organization(
        name=(form_data["name"] or "").strip(),
        slug=unique_slug(Organization, form_data["name"]),
        industry=(form_data.get("industry") or "Technology").strip(),
        location=(form_data.get("location") or "").strip(),
        website=(form_data.get("website") or "").strip(),
        contact_email=(form_data.get("contact_email") or "").strip(),
        description=(form_data.get("description") or "").strip(),
        created_by=creator_id,
        is_verified=True,
    )
    db.session.add(org)
    db.session.flush()

    membership = OrganizationMember(
        organization_id=org.id,
        user_id=creator_id,
        member_role="admin",
        status="active",
    )
    db.session.add(membership)
    log_activity(creator_id, "created_organization", "organization", org.id, f"Created {org.name}")
    db.session.commit()
    return org


def update_organization(org: Organization, form_data: dict, actor_id: int) -> Organization:
    """Update organization profile details."""
    org.name = (form_data["name"] or "").strip()
    org.industry = (form_data.get("industry") or org.industry).strip()
    org.location = (form_data.get("location") or "").strip()
    org.website = (form_data.get("website") or "").strip()
    org.contact_email = (form_data.get("contact_email") or "").strip()
    org.description = (form_data.get("description") or "").strip()
    log_activity(actor_id, "updated_organization", "organization", org.id, f"Updated {org.name}")
    db.session.commit()
    return org


def add_or_update_member(org: Organization, user_id: int, member_role: str, actor_id: int) -> OrganizationMember:
    """Enroll a user in an organization or update their role."""
    existing = OrganizationMember.query.filter_by(organization_id=org.id, user_id=user_id).first()
    if existing:
        existing.member_role = member_role
        existing.status = "active"
        member = existing
    else:
        member = OrganizationMember(
            organization_id=org.id,
            user_id=user_id,
            member_role=member_role,
            status="active",
        )
        db.session.add(member)

    create_notification(
        user_id=user_id,
        title=f"Added to {org.name}",
        message=f"You have been assigned the {member_role} role in {org.name}.",
        category="system",
        link_url=f"/organizations/{org.id}",
    )
    log_activity(
        actor_id,
        "updated_org_member",
        "organization",
        org.id,
        f"Assigned user #{user_id} as {member_role}",
    )
    db.session.commit()
    return member


def get_organization_stats(org_id: int) -> dict:
    """Return operational metrics for an organization dashboard."""
    members_count = OrganizationMember.query.filter_by(organization_id=org_id, status="active").count()
    assessments_count = Assessment.query.filter_by(organization_id=org_id).count()
    verifications_count = SkillVerification.query.filter_by(organization_id=org_id, status="verified").count()
    return {
        "members_count": members_count,
        "assessments_count": assessments_count,
        "verifications_count": verifications_count,
    }



def get_organization_readiness_summary(org_id: int) -> dict:
    """Compute active evaluator/candidate headcounts and readiness flag for an organization."""
    stats = get_organization_stats(org_id)
    evaluators = OrganizationMember.query.filter_by(organization_id=org_id, member_role="evaluator", status="active").count()
    candidates = OrganizationMember.query.filter_by(organization_id=org_id, member_role="candidate", status="active").count()
    return {
        **stats,
        "active_evaluators": evaluators,
        "active_candidates": candidates,
        "is_ready": evaluators >= 1 and stats["assessments_count"] >= 1,
    }
