"""Assessment question and MCQ option builder form."""

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class QuestionForm(FlaskForm):
    question_type = SelectField(
        "Question Type",
        choices=[
            ("mcq", "Multiple Choice (Auto-Scored)"),
            ("descriptive", "Descriptive / Architecture Response"),
            ("code_snippet", "Code Implementation / Debugging Response"),
        ],
        default="mcq",
    )
    section_title = StringField("Section Name (Optional)", validators=[Optional(), Length(max=140)])
    prompt = TextAreaField("Question Prompt", validators=[DataRequired(), Length(min=5, max=3000)])
    code_context = TextAreaField("Code Snippet / Reference Context (Optional)", validators=[Optional(), Length(max=3000)])
    marks = IntegerField("Marks", validators=[DataRequired(), NumberRange(min=1, max=100)], default=10)
    option_a = StringField("Option A", validators=[Optional(), Length(max=500)])
    option_b = StringField("Option B", validators=[Optional(), Length(max=500)])
    option_c = StringField("Option C", validators=[Optional(), Length(max=500)])
    option_d = StringField("Option D", validators=[Optional(), Length(max=500)])
    correct_option = SelectField(
        "Correct Option (for MCQ)",
        choices=[("A", "Option A"), ("B", "Option B"), ("C", "Option C"), ("D", "Option D")],
        default="A",
    )
    expected_keywords = StringField("Expected Key Concepts (comma-separated, for descriptive)", validators=[Optional(), Length(max=255)])
    explanation = TextAreaField("Answer Explanation / Evaluator Guide", validators=[Optional(), Length(max=1500)])
    submit = SubmitField("Save Question")
