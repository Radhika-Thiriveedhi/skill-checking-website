"""SkillCategory model grouping individual technical and soft skills."""

from extensions import db


class SkillCategory(db.Model):
    """Logical category such as Backend Engineering, Databases, or Communication."""

    __tablename__ = "skill_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text, default="")
    icon = db.Column(db.String(60), default="bi-layers")
    color_token = db.Column(db.String(40), default="pine")

    skills = db.relationship("Skill", back_populates="category", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<SkillCategory {self.name}>"
