"""Practical project submission form with repository URL and file uploads."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional, URL


class ProjectSubmissionForm(FlaskForm):
    task_id = SelectField("Practical Task", coerce=int, validators=[DataRequired()])
    title = StringField("Submission Title", validators=[DataRequired(), Length(min=4, max=180)])
    tech_stack = StringField("Technologies & Libraries Used", validators=[Optional(), Length(max=200)])
    github_url = StringField("GitHub / Git Repository URL", validators=[Optional(), URL()])
    live_demo_url = StringField("Live Demo / Walkthrough URL (Optional)", validators=[Optional(), URL()])
    summary = TextAreaField(
        "Architecture Notes & Implementation Summary",
        validators=[DataRequired(), Length(min=15, max=5000)],
    )
    project_file = FileField(
        "Upload Project Archive or Source File (ZIP, PY, JS, SQL, PDF, MD)",
        validators=[
            Optional(),
            FileAllowed(
                ["py", "js", "ts", "html", "css", "sql", "java", "c", "cpp", "go", "rs", "json", "md", "txt", "zip", "tar", "gz", "pdf", "csv"],
                "Allowed formats: source files, zip/tar archives, markdown, or PDF.",
            ),
        ],
    )
    submit = SubmitField("Submit Practical Project")
