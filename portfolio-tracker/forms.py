"""Forms for Portfolio Tracker app."""

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, PasswordField, FloatField, SubmitField
from wtforms.validators import InputRequired, Length, Email, NumberRange, DataRequired

from models import Asset

class NewAssetForm(FlaskForm):
    """Form for creating new asset."""
    # type = SelectField("Asset Type", choices=[(1, 'Stock'), (2, 'Crypto')], coerce=int, validators=[InputRequired()])
    name = StringField("Name", validators=[InputRequired(), Length(min=1, max=50)])
    ticker = StringField("Ticker", validators=[InputRequired(), Length(min=1, max=10)])
    address = StringField("Address")
    # amount = FloatField("Amount", validators=[InputRequired()])

class EditAssetForm(FlaskForm):
    """Form for editing existing asset."""
    name = StringField("Name", render_kw={'disabled': 'disabled'})
    ticker = StringField("Ticker", render_kw={'disabled': 'disabled'})
    address = StringField("Address", render_kw={'disabled': 'disabled'})
    amount = FloatField("Amount", validators=[InputRequired()])   


class NewUserForm(FlaskForm):
    """Form for creating a new user."""
    username = StringField("Username", validators=[InputRequired(), Length(min=3, max=25)])
    email = StringField("Email", validators=[InputRequired(), Email(message="Invalid email address")])
    password = PasswordField("Password", validators=[InputRequired(), Length(min=6, message="Password should be at least 6 characters")])
    image_url = StringField("Image_URL")

class LoginForm(FlaskForm):
    """Form for logging in"""
    username = StringField("Username", validators=[InputRequired(), Length(min=3, max=25)])
    password = PasswordField("Password", validators=[InputRequired(), Length(min=6, message="Password should be at least 6 characters")])

class NonValidatingSelectField(SelectField):
    def pre_validate(self, form):
        pass

class UserAssetForm(FlaskForm):
    asset = NonValidatingSelectField('Asset', choices=[], validators=[InputRequired()])
    amount = FloatField('Amount', validators=[InputRequired(), NumberRange(min=0.01)])

    def __init__(self, *args, **kwargs):
        super(UserAssetForm, self).__init__(*args, **kwargs)
        self.asset.choices = [(asset.id, f"{asset.name} ({asset.ticker})") for asset in Asset.query.all()]
        print(f"Asset choices: {self.asset.choices}")  # Debugging line to check choices