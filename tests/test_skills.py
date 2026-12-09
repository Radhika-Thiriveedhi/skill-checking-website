"""Skill catalog and candidate skill association tests."""

from app.models.candidate_skill import CandidateSkill
from app.models.skill import Skill
from app.models.skill_category import SkillCategory
from tests.conftest import login_as


def test_evaluator_adds_skill_and_candidate_claims_it(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        cat = SkillCategory.query.first()
        cat_id = cat.id

    resp = client.post(
        "/skills/add",
        data={
            "category_id": cat_id,
            "name": "Docker & Containers",
            "difficulty_level": "Intermediate",
            "passing_score_threshold": 75,
            "description": "Multi-stage Dockerfiles and container security.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Docker &amp; Containers" in resp.data or b"Docker & Containers" in resp.data

    client.get("/auth/logout")
    login_as(client, "rohan.deshmukh@example.com", "Candidate@123")
    with app.app_context():
        skill = Skill.query.filter_by(name="Docker & Containers").first()
        skill_id = skill.id

    add_resp = client.post(
        "/skills/candidate",
        data={
            "skill_id": skill_id,
            "self_rating": "Intermediate",
            "years_used": 1.5,
            "evidence_note": "Built production Dockerfiles for Flask services.",
        },
        follow_redirects=True,
    )
    assert add_resp.status_code == 200
    with app.app_context():
        assert CandidateSkill.query.filter_by(skill_id=skill_id).first() is not None



def test_evaluator_edits_skill_and_candidate_removes_declared_skill(client, app):
    login_as(client, "arjun.menon@kaverisystems.in", "Evaluator@123")
    with app.app_context():
        sk = Skill.query.first()
        sk_id, cat_id = sk.id, sk.category_id

    edit_res = client.post(
        f"/skills/{sk_id}/edit",
        data={
            "category_id": cat_id,
            "name": "Python Systems Engineering",
            "difficulty_level": "Advanced",
            "passing_score_threshold": 75,
            "description": "Updated competency threshold.",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200 and b"Python Systems Engineering" in edit_res.data

    login_as(client, "dev.kulkarni@example.com", "Candidate@123")
    client.post(
        "/skills/candidate",
        data={"skill_id": sk_id, "self_rating": "Intermediate", "years_used": 2.0},
        follow_redirects=True,
    )
    with app.app_context():
        cs = CandidateSkill.query.filter_by(skill_id=sk_id).order_by(CandidateSkill.id.desc()).first()
        cs_id = cs.id

    rem = client.post(f"/skills/candidate/{cs_id}/remove", follow_redirects=True)
    assert rem.status_code == 200
    assert client.get(f"/skills/?category={cat_id}").status_code == 200



def test_missing_skill_returns_404(client):
    assert client.get("/skills/999999").status_code == 404
