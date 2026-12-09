"""Evaluator rubric review and verification decision form."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class EvaluationForm(FlaskForm):
    decision = SelectField(
        "Evaluation Decision",
        choices=[
            ("approved", "Approve Submission"),
            ("needs_improvement", "Request Improvements"),
            ("rejected", "Reject Submission"),
        ],
        default="approved",
        validators=[DataRequired()],
    )
    verify_skill = BooleanField("Issue official Skill Verification & Certificate if approved", default=True)
    verification_level = SelectField(
        "Verification Level (auto-suggested by score)",
        choices=[
            ("auto", "Auto-calculate from score"),
            ("Foundational", "Foundational"),
            ("Practitioner", "Practitioner"),
            ("Proficient", "Proficient"),
            ("Expert", "Expert"),
        ],
        default="auto",
    )
    strengths = TextAreaField("Observed Strengths", validators=[Optional(), Length(max=2000)])
    improvements = TextAreaField("Recommended Improvements", validators=[Optional(), Length(max=2000)])
    summary_comments = TextAreaField("Overall Evaluator Review", validators=[DataRequired(), Length(min=10, max=3000)])
    badge_note = StringField("Verification Citation Note", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Submit Evaluation")
