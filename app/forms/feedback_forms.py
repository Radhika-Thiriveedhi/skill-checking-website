"""Constructive feedback form between evaluators and candidates."""

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class FeedbackForm(FlaskForm):
    recipient_id = SelectField("Recipient", coerce=int, validators=[DataRequired()])
    category = SelectField(
        "Feedback Category",
        choices=[
            ("code_review", "Code Review & Architecture"),
            ("assessment_review", "Assessment Performance"),
            ("mentorship", "Skill Growth Mentorship"),
            ("general", "General Platform Feedback"),
        ],
        default="code_review",
    )
    rating = SelectField(
        "Constructive Rating",
        choices=[("5", "5 — Outstanding Craft"), ("4", "4 — Strong Execution"), ("3", "3 — Solid Foundation"), ("2", "2 — Needs Refinement"), ("1", "1 — Early Draft")],
        default="4",
        validators=[Optional()],
    )
    subject = StringField("Subject", validators=[DataRequired(), Length(min=3, max=180)])
    message = TextAreaField("Detailed Feedback", validators=[DataRequired(), Length(min=10, max=3000)])
    submit = SubmitField("Send Feedback")
