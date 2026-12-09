"""Candidate and evaluator profile update forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import BooleanField, FloatField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, URL


class CandidateProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    headline = StringField("Professional Headline", validators=[Optional(), Length(max=180)])
    location = StringField("Location", validators=[Optional(), Length(max=120)])
    phone = StringField("Phone", validators=[Optional(), Length(max=30)])
    bio = TextAreaField("About You", validators=[Optional(), Length(max=2000)])
    education = TextAreaField("Education Background", validators=[Optional(), Length(max=1000)])
    experience_years = FloatField("Years of Experience", validators=[Optional(), NumberRange(min=0, max=60)])
    experience_summary = TextAreaField("Work & Project Experience", validators=[Optional(), Length(max=2000)])
    github_url = StringField("GitHub URL", validators=[Optional(), URL()])
    linkedin_url = StringField("LinkedIn URL", validators=[Optional(), URL()])
    portfolio_url = StringField("Portfolio / Website URL", validators=[Optional(), URL()])
    availability_status = SelectField(
        "Availability",
        choices=[
            ("Open to Verification & Roles", "Open to Verification & Roles"),
            ("Actively Interviewing", "Actively Interviewing"),
            ("Employed — Verifying Craft", "Employed — Verifying Craft"),
            ("Freelance / Consulting", "Freelance / Consulting"),
        ],
    )
    is_public = BooleanField("Make verified profile publicly shareable", default=True)
    resume = FileField("Upload Resume (PDF/DOC/DOCX)", validators=[Optional(), FileAllowed(["pdf", "doc", "docx"])])
    avatar = FileField("Profile Photo", validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"])])
    submit = SubmitField("Save Candidate Profile")


class EvaluatorProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    title = StringField("Role Title", validators=[DataRequired(), Length(max=140)])
    specialty = StringField("Technical Specialty", validators=[DataRequired(), Length(max=180)])
    years_experience = IntegerField("Years of Experience", validators=[Optional(), NumberRange(min=0, max=60)])
    organization_id = SelectField("Affiliated Organization", coerce=int, validators=[Optional()])
    credentials_summary = TextAreaField("Credentials & Past Reviews", validators=[Optional(), Length(max=1500)])
    bio = TextAreaField("Evaluator Bio", validators=[Optional(), Length(max=2000)])
    avatar = FileField("Profile Photo", validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"])])
    submit = SubmitField("Save Evaluator Profile")
