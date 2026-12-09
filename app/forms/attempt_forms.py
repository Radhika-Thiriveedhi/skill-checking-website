"""Assessment attempt response submission form."""

from flask_wtf import FlaskForm
from wtforms import HiddenField, StringField, SubmitField, TextAreaField
from wtforms.validators import Optional


class AttemptAnswerForm(FlaskForm):
    question_id = HiddenField("Question ID")
    selected_option_id = StringField("Selected Option", validators=[Optional()])
    answer_text = TextAreaField("Your Response", validators=[Optional()])
    submit = SubmitField("Save Answer")
