"""HTTP security header and entrypoint verification tests."""


def test_security_headers_attached_to_responses(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "camera=()" in resp.headers.get("Permissions-Policy", "")
    assert resp.headers.get("Cross-Origin-Opener-Policy") == "same-origin"


def test_open_redirect_and_path_traversal_blocked(client, tmp_path):
    from app.utils.file_handler import resolve_safe_path

    res = client.post(
        "/auth/login?next=//evil.example.com/phish",
        data={"email": "rohan.deshmukh@example.com", "password": "Candidate@123"},
        follow_redirects=False,
    )
    assert res.status_code == 302
    assert "evil.example.com" not in res.headers.get("Location", "")

    base = tmp_path / "safe_uploads"
    sibling = tmp_path / "safe_uploads_evil"
    base.mkdir(exist_ok=True)
    sibling.mkdir(exist_ok=True)
    (sibling / "secret.txt").write_text("x")
    assert resolve_safe_path(str(base), str(sibling / "secret.txt")) is None
    assert resolve_safe_path(str(base), "../../etc/passwd") is None
