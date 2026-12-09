"""Certificate lookup, public verification, and ReportLab PDF export tests."""

from app.models.certificate import Certificate
from tests.conftest import login_as


def test_public_certificate_verification_and_pdf_download(client, app):
    # Public unauthenticated verification
    verify_resp = client.post("/certificates/verify", data={"code": "SP-2026-PYT-7K9M"}, follow_redirects=True)
    assert verify_resp.status_code == 200
    assert b"Authentic" in verify_resp.data
    assert b"Rohan Deshmukh" in verify_resp.data

    # Authenticated PDF download
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        cert = Certificate.query.filter_by(certificate_code="SP-2026-PYT-7K9M").first()
        cert_id = cert.id

    pdf_resp = client.get(f"/certificates/{cert_id}/download")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data[:4] == b"%PDF"



def test_missing_certificate_lookup_and_revocation_invalidates_cert(client, app):
    miss = client.get("/certificates/verify/SP-2026-NONE-0000")
    assert miss.status_code == 200 and b"No SkillProof certificate found" in miss.data

    with app.app_context():
        cert = Certificate.query.filter_by(certificate_code="SP-2026-PYT-7K9M").first()
        verif_id = cert.verification_id
        cert_id = cert.id

    login_as(client, "admin@skillproof.io", "Admin@123")
    client.post(f"/verification/{verif_id}/revoke", data={"reason": "Audit revoke"}, follow_redirects=True)

    with app.app_context():
        from extensions import db

        assert db.session.get(Certificate, cert_id).is_valid is False



def test_certificate_list_and_404_routes(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    assert client.get("/certificates/").status_code == 200
    assert client.get("/certificates/999999").status_code == 404
