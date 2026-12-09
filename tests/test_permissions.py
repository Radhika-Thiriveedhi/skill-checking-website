"""Unit tests for object-level access control helpers."""
from types import SimpleNamespace

from app.models import Assessment, Organization, ProjectSubmission, User
from app.utils.permissions import (
    can_access_attempt,
    can_access_submission,
    can_edit_assessment,
    can_issue_verification,
    can_manage_organization,
    can_review_submission,
    can_view_candidate_report,
    is_admin_role,
)


def test_role_and_ownership_permission_guards(app):
    anon = SimpleNamespace(is_authenticated=False)
    with app.app_context():
        cand = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        ev = User.query.filter_by(email="arjun.menon@kaverisystems.in").first()
        org_adm = User.query.filter_by(email="meera.nair@kaverisystems.in").first()
        sup = User.query.filter_by(email="admin@skillproof.io").first()
        org = Organization.query.first()
        sub = ProjectSubmission.query.first()
        ass = Assessment.query.first()

        assert is_admin_role(org_adm) is True and is_admin_role(cand) is False
        assert can_manage_organization(sup, org) is True
        assert can_manage_organization(cand, org) is False
        assert can_edit_assessment(sup, ass) is True
        assert can_issue_verification(ev) is True and can_issue_verification(cand) is False
        assert can_review_submission(ev, sub) is True
        assert can_review_submission(cand, sub) is False
        assert can_access_submission(cand, sub) is (sub.candidate_id == cand.id)
        assert can_access_submission(anon, sub) is False
        assert can_access_attempt(anon, None) is False
        assert can_view_candidate_report(ev, cand.id) is True
