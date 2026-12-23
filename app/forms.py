"""Admin forms (Flask-WTF). Every form automatically includes a CSRF token."""
from flask_wtf import FlaskForm
from wtforms import (BooleanField, DateField, IntegerField, PasswordField, SelectField,
                     StringField, SubmitField, TextAreaField)
from wtforms.validators import (DataRequired, EqualTo, InputRequired, Length, NumberRange, Optional,
                                ValidationError)

from .models import TOPICS, Program


UR_HELP = ("Shown when a student writes in Roman Urdu. "
           "Leave empty to use the English text.")


def program_choices(include_none=False):
    choices = [(p.id, f"{p.code} - {p.name}") for p in Program.query.order_by(Program.code)]
    if include_none:
        choices.insert(0, (0, "- Not program specific -"))
    return choices


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=60)])
    password = PasswordField("Password", validators=[DataRequired(), Length(max=128)])
    submit = SubmitField("Log in")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Current password", validators=[DataRequired()])
    new_password = PasswordField("New password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField("Confirm new password",
                            validators=[DataRequired(), EqualTo("new_password", "Passwords must match.")])
    submit = SubmitField("Change password")

    def validate_new_password(self, field):
        value = field.data or ""
        if not (any(c.isdigit() for c in value) and any(c.isalpha() for c in value)):
            raise ValidationError("Use at least one letter and one number.")


class ProgramForm(FlaskForm):
    code = StringField("Program code", validators=[DataRequired(), Length(max=20)],
                       description="Short code students type, e.g. BSCS")
    name = StringField("Full name", validators=[DataRequired(), Length(max=120)])
    aliases = StringField("Other names (comma separated)", validators=[Optional(), Length(max=300)],
                          description="e.g. cs, computer science. The chatbot recognises these words.")
    department = StringField("Department", validators=[Optional(), Length(max=120)])
    duration = StringField("Duration", default="4 years (8 semesters)",
                           validators=[DataRequired(), Length(max=60)])
    seats = IntegerField("Seats", validators=[Optional(), NumberRange(min=0, max=10000)])
    shift = SelectField("Shift", choices=["Morning", "Evening", "Morning & Evening"])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    description_ur = TextAreaField("Description in Roman Urdu (optional)",
                                   validators=[Optional(), Length(max=2000)], description=UR_HELP)
    submit = SubmitField("Save")


class FeeForm(FlaskForm):
    program_id = SelectField("Program", coerce=int, validators=[DataRequired()])
    admission_fee = IntegerField("Admission fee (one-time, Rs)", default=0,
                                 validators=[InputRequired(message="Enter 0 if none."), NumberRange(min=0)])
    tuition_per_semester = IntegerField("Tuition fee per semester (Rs)",
                                        validators=[InputRequired(), NumberRange(min=0)])
    other_charges = IntegerField("Other charges per semester (Rs)", default=0,
                                 validators=[Optional(), NumberRange(min=0)])
    notes = StringField("Notes", validators=[Optional(), Length(max=300)])
    notes_ur = StringField("Notes in Roman Urdu (optional)", validators=[Optional(), Length(max=300)],
                           description=UR_HELP)
    submit = SubmitField("Save")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.program_id.choices = program_choices()


class EligibilityForm(FlaskForm):
    program_id = SelectField("Program", coerce=int, validators=[DataRequired()])
    min_percentage = IntegerField("Minimum marks in Intermediate (%)",
                                  validators=[InputRequired(), NumberRange(min=0, max=100)])
    criteria = TextAreaField("Eligibility criteria", validators=[DataRequired(), Length(max=2000)])
    criteria_ur = TextAreaField("Eligibility criteria in Roman Urdu (optional)",
                                validators=[Optional(), Length(max=2000)], description=UR_HELP)
    entry_test_required = BooleanField("Entry test required", default=True)
    submit = SubmitField("Save")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.program_id.choices = program_choices()


class DeadlineForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=150)],
                        description="e.g. Last date to submit application")
    date = DateField("Date", validators=[DataRequired()])
    session = StringField("Session", validators=[Optional(), Length(max=40)],
                          description="e.g. Spring 2027")
    description = StringField("Description", validators=[Optional(), Length(max=300)])
    title_ur = StringField("Title in Roman Urdu (optional)", validators=[Optional(), Length(max=150)],
                           description=UR_HELP)
    description_ur = StringField("Description in Roman Urdu (optional)",
                                 validators=[Optional(), Length(max=300)])
    submit = SubmitField("Save")


class DocumentForm(FlaskForm):
    name = StringField("Document", validators=[DataRequired(), Length(max=150)])
    description = StringField("Description", validators=[Optional(), Length(max=300)])
    required_for = StringField("Required for", default="All programs",
                               validators=[DataRequired(), Length(max=120)])
    name_ur = StringField("Document name in Roman Urdu (optional)",
                          validators=[Optional(), Length(max=150)], description=UR_HELP)
    description_ur = StringField("Description in Roman Urdu (optional)",
                                 validators=[Optional(), Length(max=300)])
    required_for_ur = StringField("Required for, in Roman Urdu (optional)",
                                  validators=[Optional(), Length(max=120)])
    submit = SubmitField("Save")


class FAQForm(FlaskForm):
    topic = SelectField("Topic", choices=TOPICS)
    question = StringField("Question", validators=[DataRequired(), Length(max=300)])
    alt_questions = TextAreaField("Other ways students ask it (one per line)",
                                  validators=[Optional(), Length(max=3000)],
                                  description="English or Roman Urdu. More wordings = better matching.")
    answer = TextAreaField("Answer", validators=[DataRequired(), Length(max=5000)],
                           description="Plain text. Use **bold** and start lines with • for bullets.")
    answer_ur = TextAreaField("Answer in Roman Urdu (optional)",
                              validators=[Optional(), Length(max=5000)],
                              description="Shown when a student writes in Roman Urdu. "
                                          "Leave empty to use the English answer.")
    program_id = SelectField("Program (optional)", coerce=int, default=0)
    active = BooleanField("Active (used by the chatbot)", default=True)
    submit = SubmitField("Save")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.program_id.choices = program_choices(include_none=True)


class SettingForm(FlaskForm):
    value = TextAreaField("Value", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Save")
