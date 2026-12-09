"""Candidate profile, search, and public dossier tests."""

from tests.conftest import login_as


def test_candidate_profile_view_and_edit(client):
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    resp = client.get("/profile/candidate")
    assert resp.status_code == 200
    assert b"Rohan Deshmukh" in resp.data

    edit_resp = client.post(
        "/profile/edit",
        data={
            "full_name": "Rohan Deshmukh",
            "headline": "Senior Python Craftsman",
            "location": "Pune, India",
            "experience_years": 3.0,
            "availability_status": "Open to Verification & Roles",
            "is_public": "y",
        },
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    assert b"Senior Python Craftsman" in edit_resp.data


def test_public_profile_and_evaluator_search(client):
    public_resp = client.get("/profile/public/rohan_deshmukh")
    assert public_resp.status_code == 200
    assert b"Verified Python" in public_resp.data

    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    search_resp = client.get("/candidates/search?q=Rohan&verified_only=1")
    assert search_resp.status_code == 200
    assert b"Rohan Deshmukh" in search_resp.data
