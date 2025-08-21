from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from wtforms.fields import DateField, SelectField
from models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=7, max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Create Account')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username is already taken.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError('Email is already registered.')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')

class RequestPickupForm(FlaskForm):
    address = TextAreaField('Pickup Address', validators=[DataRequired(), Length(min=5)])
    pickup_date = DateField('Pickup Date', validators=[DataRequired()], format='%Y-%m-%d')
    time_slot = SelectField(
        'Preferred Time',
        choices=[('Morning','Morning (8–11am)'),('Afternoon','Afternoon (12–3pm)'),('Evening','Evening (4–7pm)')],
        validators=[DataRequired()]
    )
    waste_type = SelectField(
        'Waste Type',
        choices=[('Household','Household'),('Organic','Organic'),('Plastic','Plastic'),('Metal','Metal'),('Glass','Glass'),('Other','Other')],
        validators=[DataRequired()]
    )
    notes = TextAreaField('Notes (optional)')
    submit = SubmitField('Request Pickup')

class SettingsForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=7, max=20)])
    submit_save = SubmitField('Save Changes')

class DeleteAccountForm(FlaskForm):
    submit_delete = SubmitField('Delete My Account')

class EmptyForm(FlaskForm):
    submit = SubmitField('Submit')
