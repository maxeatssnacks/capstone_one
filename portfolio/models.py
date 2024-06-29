"""Models for Portfolio Tracker app"""

from datetime import datetime

from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy

bcrypt = Bcrypt()
db = SQLAlchemy()

class User(db.Model):
    """Users Table."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String, nullable=False)
    email = db.Column(db.String, nullable=False)
    password = db.Column(db.String, nullable=False)
    image_url = db.Column(db.String, default='')

    #
    # May need to establish relationship between UserAssets
    #

    # Yoinked from Twitter Clone Example
    @classmethod
    def signup(cls, username, email, password, image_url):
        """Sign up user.

        Hashes password and adds user to system.
        """

        hashed_pwd = bcrypt.generate_password_hash(password).decode('UTF-8')

        user = User(
            username=username,
            email=email,
            password=hashed_pwd,
            image_url=image_url,
        )

        db.session.add(user)
        return user

    @classmethod
    def authenticate(cls, username, password):
        """Find user with `username` and `password`.

        This is a class method (call it on the class, not an individual user.)
        It searches for a user whose password hash matches this password
        and, if it finds such a user, returns that user object.

        If can't find matching user (or if password is wrong), returns False.
        """

        user = cls.query.filter_by(username=username).first()

        if user:
            is_auth = bcrypt.check_password_hash(user.password, password)
            if is_auth:
                return user

        return False
    

class Asset(db.Model):
    """Assets Table."""

    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String, nullable=False)
    ticker = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    price = db.Column(db.Float, default=1.0)

    def __init__(self, name, ticker, address, price=1.0):
        self.name = name
        self.ticker = ticker
        self.address = address
        self.price = price

    #
    # Will need to establish relationship here
    #

    @classmethod
    def create_asset(cls, name, ticker, address):
        """Creates an asset"""

        asset = Asset(
            name = name,
            ticker = ticker,
            address = address or ""
        )
        db.session.add(asset)
        db.session.commit()
        return asset
    
class UserAsset(db.Model):
    """User's Assets Table."""

    __tablename__ = "users_assets"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)

    user = db.relationship('User', backref=db.backref('users_assets', lazy=True))
    asset = db.relationship('Asset', backref=db.backref('users_assets', lazy=True))

def connect_db(app):
    """Connect to database."""
    
    db.app = app
    db.init_app(app)