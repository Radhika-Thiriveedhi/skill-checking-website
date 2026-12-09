"""Assessment and practical task authoring forms."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class AssessmentForm(FlaskForm):
    title = StringField("Assessment Title", validators=[DataRequired(), Length(min=3, max=180)])
    skill_id = SelectField("Primary Verified Skill", coerce=int, validators=[DataRequired()])
    organization_id = SelectField("Organization", coerce=int, validators=[Optional()])
    difficulty = SelectField(
        "Difficulty Level",
        choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")],
        default="Intermediate",
    )
    duration_minutes = IntegerField(
        "Time Limit (Minutes)", validators=[DataRequired(), NumberRange(min=5, max=240)], default=30
    )
    total_marks = IntegerField(
        "Target Total Marks", validators=[DataRequired(), NumberRange(min=10, max=500)], default=100
    )
    passing_marks = IntegerField(
        "Passing Marks", validators=[DataRequired(), NumberRange(min=1, max=500)], default=65
    )
    description = TextAreaField("Overview", validators=[Optional(), Length(max=2000)])
    instructions = TextAreaField("Candidate Instructions", validators=[Optional(), Length(max=2000)])
    is_published = BooleanField("Publish immediately for assignment & attempts", default=True)
    allow_retake = BooleanField("Allow candidate retakes", default=True)
    submit = SubmitField("Save Assessment")


class PracticalTaskForm(FlaskForm):
    title = StringField("Practical Task Title", validators=[DataRequired(), Length(min=4, max=180)])
    skill_id = SelectField("Target Skill", coerce=int, validators=[DataRequired()])
    assessment_id = SelectField("Linked Assessment (Optional)", coerce=int, validators=[Optional()])
    organization_id = SelectField("Organization", coerce=int, validators=[Optional()])
    difficulty = SelectField(
        "Difficulty",
        choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")],
        default="Intermediate",
    )
    max_score = IntegerField("Maximum Score", validators=[DataRequired(), NumberRange(min=20, max=200)], default=100)
    deadline_days = IntegerField("Submission Window (Days)", validators=[DataRequired(), NumberRange(min=1, max=60)], default=7)
    rubric_preset = SelectField(
        "Evaluation Rubric Preset",
        choices=[
            ("python", "Python / Backend Engineering (Correctness 30, Problem Solving 25, Quality 20, Errors 15, Docs 10)"),
            ("sql", "SQL & Database Architecture (Accuracy 30, Normalization 25, Indexing 20, Safety 15, Readability 10)"),
            ("frontend", "Frontend & UI Craft (HTML/A11y 25, Visual Craft 25, JS State 25, Polish 15, Docs 10)"),
            ("communication", "Technical Communication (Clarity 30, Accuracy 25, Empathy 20, Examples 15, Conciseness 10)"),
            ("default", "General Practical Craft Rubric (100 Marks)"),
        ],
        default="python",
    )
    description = TextAreaField("Task Summary", validators=[DataRequired(), Length(max=2000)])
    instructions = TextAreaField("Detailed Technical Specifications", validators=[DataRequired(), Length(max=5000)])
    deliverables = TextAreaField("Required Deliverables", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Create Practical Task")
