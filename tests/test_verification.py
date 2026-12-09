"""Skill verification registry and revocation workflow tests."""

from extensions import db
from app.models.skill_verification import SkillVerification
from tests.conftest import login_as


def test_verification_pages_and_revoke_flow(client, app):
    login_as(client, "admin@skillproof.io", "Admin@123")
    list_resp = client.get("/verification/")
    assert list_resp.status_code == 200
    assert b"SPV-2026-PYT-8841A" in list_resp.data

    with app.app_context():
        verif = SkillVerification.query.filter_by(verification_code="SPV-2026-PYT-8841A").first()
        verif_id = verif.id

    detail_resp = client.get(f"/verification/skill/{verif_id}")
    assert detail_resp.status_code == 200

    revoke_resp = client.post(
        f"/verification/{verif_id}/revoke",
        data={"reason": "Test audit revocation"},
        follow_redirects=True,
    )
    assert revoke_resp.status_code == 200
    with app.app_context():
        assert db.session.get(SkillVerification, verif_id).status == "revoked"
