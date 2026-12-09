"""JSON diagnostic API contract tests across SkillProof blueprints."""
from tests.conftest import login_as


def test_health_and_overview_json_apis(client):
    assert client.get("/health").get_json()["status"] == "ok"
    res = client.get("/api/overview")
    assert res.status_code == 200
    counts = res.get_json()["counts"]
    assert counts["skills"] >= 3 and counts["organizations"] >= 2


def test_skills_and_categories_json_apis(client):
    res = client.get("/skills/api/list")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 3
    cats = client.get("/skills/api/categories")
    assert cats.status_code == 200
    assert cats.get_json()["count"] >= 2
