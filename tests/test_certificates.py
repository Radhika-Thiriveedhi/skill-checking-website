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
