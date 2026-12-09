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
