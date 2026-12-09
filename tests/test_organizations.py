"""Organization creation, edit, and member management tests."""

from app.models.organization import Organization
from tests.conftest import login_as


def test_org_admin_can_create_and_manage_organization(client, app):
    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")
    resp = client.post(
        "/organizations/add",
        data={
            "name": "Deccan Cloud Guild",
            "industry": "Cloud Infrastructure",
            "location": "Hyderabad, India",
            "contact_email": "guild@deccancloud.in",
            "description": "Evaluating distributed systems reliability.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Deccan Cloud Guild" in resp.data

    with app.app_context():
        org = Organization.query.filter_by(name="Deccan Cloud Guild").first()
        assert org is not None
        assert org.slug == "deccan-cloud-guild"



def test_org_edit_and_member_assignment(client, app):
    from app.models import User

    login_as(client, "meera.nair@kaverisystems.in", "OrgAdmin@123")
    edit_res = client.post(
        "/organizations/1/edit",
        data={
            "name": "Kaveri Distributed Systems",
            "industry": "Cloud Platforms",
            "location": "Bengaluru",
            "website": "https://kaverisystems.example.com",
            "contact_email": "talent@kaverisystems.in",
            "description": "Updated engineering verification guild.",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200 and b"Kaveri Distributed Systems" in edit_res.data

    with app.app_context():
        dev = User.query.filter_by(email="dev.kulkarni@example.com").first()
        dev_id = dev.id

    mem_res = client.post(
        "/organizations/1/members",
        data={"user_id": dev_id, "member_role": "candidate"},
        follow_redirects=True,
    )
    assert mem_res.status_code == 200 and b"Dev Kulkarni" in mem_res.data



def test_super_admin_toggles_organization_verification(client, app):
    from extensions import db

    login_as(client, "admin@skillproof.io", "Admin@123")
    before = db.session.get(Organization, 1).is_verified
    client.post("/admin/organizations/1/verify", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Organization, 1).is_verified is (not before)
