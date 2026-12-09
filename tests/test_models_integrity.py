"""Database model property, repr, and relationship integrity tests."""
from app.models import Assessment, Organization, Skill, User


def test_user_and_assessment_model_properties(app):
    with app.app_context():
        rohan = User.query.filter_by(email="rohan.deshmukh@example.com").first()
        assert rohan is not None
        assert rohan.initials == "RD"
        assert "rohan" in repr(rohan)
        ass = Assessment.query.first()
        assert ass.question_count >= 1
        assert ass.computed_total_marks >= 1
        assert ass.title in repr(ass)



def test_organization_and_skill_model_relationships(app):
    with app.app_context():
        org = Organization.query.first()
        skill = Skill.query.first()
        assert org is not None and org.name in repr(org)
        assert skill is not None and skill.category is not None
        assert skill.name in repr(skill)
