import os

from flask import Flask, redirect, render_template, url_for, request, flash, session, g
from flask_debugtoolbar import DebugToolbarExtension
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_

from models import db, connect_db, Asset, User, UserAsset
from forms import NewAssetForm, NewUserForm, LoginForm, UserAssetForm, EditAssetForm

CURR_USER_KEY = "curr_user"

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'postgresql:///portfolio-tracker')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ECHO'] = True
app.config['DEBUG'] = True
app.config["DEBUG_TB_INTERCEPT_REDIRECTS"] = True
app.config['SECRET_KEY'] = os.environ.get("SECRET_KEY", "I'LL NEVER TELL!!")
toolbar = DebugToolbarExtension(app)

connect_db(app)
db.create_all()

##############################################################################
# User signup/login/logout

@app.before_request
def add_user_to_g():
    """If we're logged in, add curr user to Flask global."""

    if CURR_USER_KEY in session:
        g.user = User.query.get(session[CURR_USER_KEY])

    else:
        g.user = None


def do_login(user):
    """Log in user."""

    session[CURR_USER_KEY] = user.id


def do_logout():
    """Logout user."""

    if CURR_USER_KEY in session:
        del session[CURR_USER_KEY]

##############################################################################
# General user routes:

@app.route("/")
def root():
    """Redirects to /homepage"""

    return redirect("/homepage")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    """Let's sign up the new visitor"""
    
    form = NewUserForm()

    if form.validate_on_submit():
        try:
            user = User.signup(
                username=form.username.data,
                password=form.password.data,
                email=form.email.data,
                image_url=form.image_url.data or User.image_url.default.arg,
            )
            db.session.commit()
        
        except IntegrityError:
            flash("Username is already taken", 'danger')
            return render_template('users/signup.html', form=form)
        
        do_login(user)

        return redirect("/")


    return render_template('users/signup.html', form=form)

@app.route('/login', methods=["GET", "POST"])
def login():
    """Handle user login."""

    form = LoginForm()

    if form.validate_on_submit():
        user = User.authenticate(form.username.data,
                                 form.password.data)

        if user:
            do_login(user)
            db.session.commit()
            flash(f"Hello, {user.username}!", "success")
            return redirect("/")

        flash("Invalid credentials.", 'danger')

    return render_template('users/login.html', form=form)

@app.route('/logout')
def logout():
    """Handle logout of user."""

    if CURR_USER_KEY in session:
        do_logout()
        flash(f"You've been logged out!", "success")
        return redirect('/')


##############################################################################
# Asset routes:
    
@app.route('/add-asset', methods=["GET", "POST"])
def add_asset():
    """Handle adding new asset."""

    form = NewAssetForm()

    if form.validate_on_submit():
        asset = Asset.create_asset(form.type.data, form.name.data, form.ticker.data, form.address.data)
        
        if asset:
            db.session.commit()
            flash(f"{asset.name} - ${asset.ticker} has been added!", "success")
            return redirect("/")
        else:
            flash("This asset already exists!", "danger")
    
    return render_template('assets/newAssetForm.html', form=form)

@app.route('/edit-asset/<int:user_asset_id>', methods=["GET", "POST"])
def edit_asset(user_asset_id):
    """Handle editing an existing asset."""

    # Retrieve the user's asset amount
    user_asset = UserAsset.query.filter_by(user_id=g.user.id, id=user_asset_id).first_or_404()
    asset_details = Asset.query.get_or_404(user_asset.asset_id)
    
    # Create the form
    form = EditAssetForm()

    if request.method == "GET":
        # Populate the form with the existing data
        form.name.data = asset_details.name
        form.ticker.data = asset_details.ticker
        form.address.data = asset_details.address
        form.amount.data = user_asset.amount

    if form.validate_on_submit():
        # Update the existing asset details
        user_asset.amount = form.amount.data

        try:
            db.session.commit()
            flash(f"{asset_details.name} - {asset_details.ticker} has been updated!", "success")
            return redirect(url_for('homepage'))
        except Exception as e:
            db.session.rollback()
            flash("An error occurred while updating the asset.", "danger")
            print(e)

    return render_template('assets/editAssetForm.html', form=form, user_asset_id=user_asset_id)

@app.route('/delete-asset/<int:user_asset_id>', methods=["POST"])
def delete_asset(user_asset_id):
    """Handle deleting a user's asset."""

    try:
        # Retrieve the user's asset
        user_asset = UserAsset.query.filter_by(user_id=g.user.id, id=user_asset_id).first_or_404()

        # Delete the user's asset
        db.session.delete(user_asset)
        db.session.commit()

        flash("Asset has been deleted successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash("An error occurred while deleting the asset.", "danger")
        print(e)

    return redirect('/homepage')


##############################################################################
# Homepage and error pages

@app.route('/homepage', methods=["GET", "POST"])
def homepage():
    """Show homepage:
    - anon users: redirect to landing page
    - logged in: bring user to dashboard
    """
    
    if g.user:

        form = UserAssetForm()        

        form.asset.choices = [(asset.id, f"{asset.name} ({asset.ticker})") for asset in Asset.query.all()]
        print(f"Asset choices: {form.asset.choices}")

        try:
            if form.validate_on_submit():
                print("Form validated")
                print("Asset ID:", form.asset.data)
                print("Amount:", form.amount.data)
                asset_id = int(form.asset.data)
                amount = float(form.amount.data)

                # Check if the asset already exists for the user
                existing_asset = UserAsset.query.filter_by(user_id=g.user.id, asset_id=asset_id).first()
                print("Existing asset:", existing_asset)

                if existing_asset:
                    existing_asset.amount += amount
                    print(f"Updated existing asset amount: {existing_asset.amount}")
                else:
                    user_asset = UserAsset(user_id=g.user.id, asset_id=asset_id, amount=amount)
                    db.session.add(user_asset)
                    print(f"Added new asset: user_id={g.user.id}, asset_id={asset_id}, amount={amount}")

                db.session.commit()
                flash('Asset added to your portfolio!', 'success')
                assets = UserAsset.query.filter_by(user_id=g.user.id).all()
                return render_template('home.html', form=form, assets=assets)
            else:
                print("Form did not validate")
                print("Submitted asset value:", form.asset.data)  # Add this line
                print("G.user.id =", g.user.id)
                print(form.errors)

            assets = UserAsset.query.filter_by(user_id=g.user.id).all()

            print("User assets:", assets)
            return render_template('home.html', form=form, assets=assets)
        
        except Exception as e:
            db.session.rollback()
            print(f"An error occurred: {e}")
            flash('An error occurred while adding the asset. Please try again.', 'success')
            return redirect('/homepage')
        
    return redirect('/home-anon')

@app.route('/home-anon', methods=["GET"])
def home_anon():
    return render_template('home-anon.html')


##############################################################################
# Turn off all caching in Flask
#   (useful for dev; in production, this kind of stuff is typically
#   handled elsewhere)
#
# https://stackoverflow.com/questions/34066804/disabling-caching-in-flask

@app.after_request
def add_header(req):
    """Add non-caching headers on every request."""

    req.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    req.headers["Pragma"] = "no-cache"
    req.headers["Expires"] = "0"
    req.headers['Cache-Control'] = 'public, max-age=0'
    return req