"""Skill catalog and candidate skill association forms."""

from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class SkillForm(FlaskForm):
    category_id = SelectField("Skill Category", coerce=int, validators=[DataRequired()])
    name = StringField("Skill Name", validators=[DataRequired(), Length(min=2, max=100)])
    difficulty_level = SelectField(
        "Baseline Difficulty",
        choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")],
        default="Intermediate",
    )
    passing_score_threshold = IntegerField(
        "Passing Verification Score (%)",
        validators=[DataRequired(), NumberRange(min=40, max=100)],
        default=70,
    )
    description = TextAreaField("Skill Scope & Practical Expectations", validators=[Optional(), Length(max=1500)])
    submit = SubmitField("Save Skill")


class CandidateSkillForm(FlaskForm):
    skill_id = SelectField("Select Skill", coerce=int, validators=[DataRequired()])
    self_rating = SelectField(
        "Current Proficiency Level",
        choices=[
            ("Beginner", "Beginner"),
            ("Intermediate", "Intermediate"),
            ("Advanced", "Advanced"),
            ("Expert", "Expert"),
        ],
        default="Intermediate",
    )
    years_used = FloatField("Years Practicing", validators=[Optional(), NumberRange(min=0, max=40)], default=1.0)
    evidence_note = TextAreaField("Brief Evidence / Context", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Add Skill to Profile")
