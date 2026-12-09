"""Assessment assignment form."""

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class AssignmentForm(FlaskForm):
    assessment_id = SelectField("Assessment", coerce=int, validators=[DataRequired()])
    candidate_id = SelectField("Candidate", coerce=int, validators=[DataRequired()])
    organization_id = SelectField("Organization Context", coerce=int, validators=[Optional()])
    due_date = StringField("Due Date (YYYY-MM-DD)", validators=[Optional()])
    max_attempts = IntegerField("Allowed Attempts", validators=[DataRequired(), NumberRange(min=1, max=10)], default=2)
    notes = TextAreaField("Assignment Instructions / Notes", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Assign Assessment")
