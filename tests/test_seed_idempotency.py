"""Seed dataset population and idempotency tests."""
from app import create_app
from app.models import Assessment, Organization, Skill, User
from extensions import db
from migrations.seed import seed_demo_data


def test_seed_demo_data_populates_and_is_idempotent():
    fresh = create_app("testing")
    with fresh.app_context():
        db.create_all()
        assert User.query.count() == 0
        seed_demo_data()
        u0 = User.query.count()
        o0 = Organization.query.count()
        a0 = Assessment.query.count()
        s0 = Skill.query.count()
        assert u0 >= 7 and o0 >= 2 and a0 >= 2 and s0 >= 3

        seed_demo_data()
        assert User.query.count() == u0
        assert Organization.query.count() == o0
        assert Assessment.query.count() == a0



def test_seeded_assessments_and_orgs_present(app):
    from app.models import Assessment, Organization

    with app.app_context():
        assert Assessment.query.count() == 3
        assert Organization.query.count() >= 2
