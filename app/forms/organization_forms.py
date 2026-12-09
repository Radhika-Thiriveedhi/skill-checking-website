"""Organization management and membership forms."""

from flask_wtf import FlaskForm
from wtforms import EmailField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional, URL


class OrganizationForm(FlaskForm):
    name = StringField("Organization Name", validators=[DataRequired(), Length(min=2, max=150)])
    industry = StringField("Industry", validators=[DataRequired(), Length(max=100)])
    location = StringField("Headquarters / Location", validators=[Optional(), Length(max=120)])
    website = StringField("Website URL", validators=[Optional(), URL()])
    contact_email = EmailField("Contact Email", validators=[Optional(), Email()])
    description = TextAreaField("About Organization", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Save Organization")


class OrganizationMemberForm(FlaskForm):
    user_id = SelectField("Select Platform User", coerce=int, validators=[DataRequired()])
    member_role = SelectField(
        "Organization Role",
        choices=[
            ("evaluator", "Evaluator"),
            ("recruiter", "Recruiter / Reviewer"),
            ("admin", "Organization Admin"),
            ("candidate", "Cohort Candidate"),
        ],
        default="evaluator",
    )
    submit = SubmitField("Add / Update Member")
