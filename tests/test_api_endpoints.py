"""JSON diagnostic API contract tests across SkillProof blueprints."""
from tests.conftest import login_as


def test_health_and_overview_json_apis(client):
    assert client.get("/health").get_json()["status"] == "ok"
    res = client.get("/api/overview")
    assert res.status_code == 200
    counts = res.get_json()["counts"]
    assert counts["skills"] >= 3 and counts["organizations"] >= 2
