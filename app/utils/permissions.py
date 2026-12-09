"""Fine-grained object-level permission checks across roles."""

from app.models.organization_member import OrganizationMember
from app.utils.constants import ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN


def is_admin_role(user) -> bool:
    """Return True if user is an organization admin or super admin."""
    return bool(user and user.is_authenticated and user.role in (ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN))


def can_manage_organization(user, organization) -> bool:
    """Check if user can edit an organization or manage its members."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_SUPER_ADMIN:
        return True
    if organization.created_by == user.id:
        return True
    membership = OrganizationMember.query.filter_by(
        organization_id=organization.id, user_id=user.id, status="active"
    ).first()
    return bool(membership and membership.member_role in ("admin", "owner"))


def can_edit_assessment(user, assessment) -> bool:
    """Check if user created the assessment or is admin of its organization."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_SUPER_ADMIN:
        return True
    if assessment.created_by == user.id:
        return True
    if user.role == ROLE_ORG_ADMIN and assessment.organization:
        return can_manage_organization(user, assessment.organization)
    return False


def can_review_submission(user, submission=None) -> bool:
    """Allow evaluators, organization admins, and super admins to evaluate work."""
    if not user or not user.is_authenticated:
        return False
    if user.role in (ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN):
        if submission and submission.candidate_id == user.id:
            return False
        return True
    return False


def can_view_candidate_report(user, candidate_id: int) -> bool:
    """Allow candidates to view their own report and reviewers/admins to view any."""
    if not user or not user.is_authenticated:
        return False
    if user.id == candidate_id:
        return True
    return user.role in (ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)


def can_issue_verification(user) -> bool:
    """Check whether user may verify skills and issue certificates."""
    if not user or not user.is_authenticated:
        return False
    return user.role in (ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)



def can_access_submission(user, submission) -> bool:
    """Allow submission owner or reviewer/admin roles to view/download submission assets."""
    if not user or not user.is_authenticated or not submission:
        return False
    if submission.candidate_id == user.id:
        return True
    return user.role in (ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)


def can_access_attempt(user, attempt) -> bool:
    """Allow attempt owner or evaluator/admin roles to view attempt results."""
    if not user or not user.is_authenticated or not attempt:
        return False
    if attempt.candidate_id == user.id:
        return True
    return user.role in (ROLE_EVALUATOR, ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
