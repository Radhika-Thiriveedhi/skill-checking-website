"""Authentication and password recovery forms."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


class LoginForm(FlaskForm):
    email = StringField("Email Address", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField("Email Address", validators=[DataRequired(), Email()])
    role = SelectField(
        "Account Type",
        choices=[
            ("candidate", "Candidate — Prove & Verify Skills"),
            ("evaluator", "Evaluator — Author & Grade Assessments"),
            ("org_admin", "Organization Admin — Manage Talent & Teams"),
        ],
        default="candidate",
    )
    organization_name = StringField("Organization Name (for Org Admins / Evaluators)", validators=[Optional(), Length(max=150)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create Account")


class CandidateRegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField("Email Address", validators=[DataRequired(), Email()])
    headline = StringField("Professional Headline", validators=[Optional(), Length(max=180)])
    location = StringField("City / Country", validators=[Optional(), Length(max=120)])
    github_url = StringField("GitHub Profile URL", validators=[Optional(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Register as Candidate")


class EvaluatorRegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField("Work Email Address", validators=[DataRequired(), Email()])
    title = StringField("Role Title", validators=[DataRequired(), Length(max=140)])
    specialty = StringField("Primary Domain Specialty", validators=[DataRequired(), Length(max=180)])
    years_experience = StringField("Years of Experience", validators=[Optional()])
    organization_id = SelectField("Affiliated Organization (Optional)", coerce=int, validators=[Optional()])
    bio = TextAreaField("Evaluation Philosophy & Credentials", validators=[Optional()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Register as Evaluator")


class ForgotPasswordForm(FlaskForm):
    email = StringField("Registered Email Address", validators=[DataRequired(), Email()])
    submit = SubmitField("Generate Reset Link")


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Update Password")
