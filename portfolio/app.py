import os
import requests
import locale

from flask import Flask, redirect, render_template, url_for, request, flash, session, g
from flask_debugtoolbar import DebugToolbarExtension
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy import or_, func
from sqlalchemy.orm import joinedload



from models import db, connect_db, User, Asset, UserAsset
from forms import NewAssetForm, NewUserForm, LoginForm, UserAssetForm, EditAssetForm

CURR_USER_KEY = "curr_user"

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'SUPABASE_DB_URL', 'postgresql:///portfolio2')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ECHO'] = False
app.config['DEBUG'] = False
app.config["DEBUG_TB_INTERCEPT_REDIRECTS"] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'it is a secret')
toolbar = DebugToolbarExtension(app)

connect_db(app)
db.create_all()

##############################################################################
# Setting up Jinja filter for currency

try:
    locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, 'en_US')
    except locale.Error:
        locale.setlocale(locale.LC_ALL, '')  # Fallback to default locale

def format_currency(value):
    try:
        return locale.currency(value, grouping=True)
    except (ValueError, locale.Error):
        # Fallback method if locale-based formatting fails
        return f"${value:,.2f}"

app.jinja_env.filters['currency'] = format_currency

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
# Homepage + Add-asset routes:
        
@app.route('/')
def is_user_logged_in():

    if g.user:
        return redirect('/home')
    
    else:
        return redirect('/home-anon')
    
@app.route('/home', methods=["GET", "POST"])
def homepage():

    if not g.user:
        redirect('/home-anon')

    form = UserAssetForm()
    form.asset.choices = [(asset.id, f"{asset.name} ({asset.ticker})") for asset in Asset.query.all()]
    show_form = False


    if request.method == 'POST':
        if form.validate_on_submit():
            # Process valid form submission
            asset_id = int(form.asset.data)
            amount = float(form.amount.data)

            existing_asset = UserAsset.query.filter_by(user_id=g.user.id, asset_id=asset_id).first()

            if existing_asset:
                existing_asset.amount += amount
            else:
                user_asset = UserAsset(user_id=g.user.id, asset_id=asset_id, amount=amount)
                db.session.add(user_asset)

            db.session.commit()
            return redirect('/home')
        else:
            # Form validation failed
            show_form = True
    
    try:
        locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
    except locale.Error:
        locale.setlocale(locale.LC_ALL, '')
    
    # assets = UserAsset.query.filter_by(user_id=g.user.id).all()
    assets2 = db.session.query(
        UserAsset.id.label('user_asset_id'),
        UserAsset.user_id,
        UserAsset.amount,
        Asset.name,
        Asset.ticker,
        Asset.address,
        Asset.price,
        (UserAsset.amount * Asset.price).label('total_value')
    ).join(Asset, UserAsset.asset_id == Asset.id)\
    .filter(UserAsset.user_id == g.user.id)\
    .all()

    total_sum = db.session.query(func.sum(UserAsset.amount * Asset.price))\
    .join(Asset, UserAsset.asset_id == Asset.id)\
    .filter(UserAsset.user_id == g.user.id)\
    .scalar()

    # cleaned_total_sum = locale.currency(total_sum, grouping=True)
    return render_template('home.html', form=form, assets=assets2, total=total_sum, show_form=show_form)

@app.route('/home-anon')
def landing_page():

    if g.user:
        return redirect('/home')

    return render_template('home-anon.html')


##############################################################################
# Sign Up, Login, and Logout route:

@app.route('/signup', methods=["GET", "POST"])
def signup_user():

    if g.user:
        return redirect('/home')
    
    form = NewUserForm()

    if form.validate_on_submit():
        try:
            user = User.signup(
                username=form.username.data,
                password=form.password.data,
                email=form.email.data,
                image_url=form.image_url.data or '/static/images/default_pfp.jpg'
            )
            db.session.commit()
        
        except:
            return render_template('users/signup.html', form=form)
        
        do_login(user)

        return redirect("/")

    return render_template('/signup.html', form=form)

@app.route('/login', methods=["GET", "POST"])
def login_user():

    if g.user:
        return redirect('/home')
    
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

    return render_template('/login.html', form=form)
    
@app.route('/logout', methods=["GET", "POST"])
def log_out_user():

    if CURR_USER_KEY in session:
        do_logout()
        flash(f"You've been logged out!", "success")
        return redirect('/')
    
##############################################################################
# Edit-Asset, Delete-User-Asset, and New-Asset route:

@app.route('/edit-asset/<int:user_asset_id>', methods=["GET", "POST"])
def edit_asset_on_dashboard(user_asset_id):
    if not g.user:
        flash("You must be logged in to add a new asset.", "warning")
        return redirect('/login')

    user_asset = UserAsset.query.filter_by(user_id=g.user.id, id=user_asset_id).first_or_404()
    asset_details = Asset.query.get_or_404(user_asset.asset_id)

    form = EditAssetForm()

    if request.method == "GET":
        form.name.data = asset_details.name
        form.ticker.data = asset_details.ticker
        form.address.data = asset_details.address
        form.amount.data = user_asset.amount

        return render_template('edit-asset.html', form=form)
    
    if form.validate_on_submit():
        user_asset.amount = form.amount.data
        db.session.commit()
        return redirect('/home')
        

@app.route('/delete-asset/<int:user_asset_id>', methods=["POST"])
def delete_asset_on_dash(user_asset_id):
    
    if not g.user:
        flash("You must be logged in to add a new asset.", "warning")
        return redirect('/login')
    
    user_asset = UserAsset.query.filter_by(user_id=g.user.id, id=user_asset_id).first_or_404()
    db.session.delete(user_asset)
    db.session.commit()

    return redirect('/home')

@app.route('/new-asset', methods=["GET", "POST"])
def new_asset():
    if not g.user:
        flash("You must be logged in to add a new asset.", "warning")
        return redirect('/login')

    form = NewAssetForm()

    if form.validate_on_submit():
        address = form.address.data.strip()  # Remove any leading/trailing whitespace

        existing_asset = Asset.query.filter_by(address=address).first()
        if existing_asset:
            flash('An asset with this address already exists.', 'warning')
            return redirect('/new-asset')
        
        url = 'https://api.dexscreener.com/latest/dex/tokens/'
        urlAPI = url + address

        try:
            resp = requests.get(urlAPI, timeout=10)
            resp.raise_for_status()  # This will raise an HTTPError for bad responses
            data = resp.json()

            if 'pairs' not in data or not data['pairs']:
                flash('No data found for this address. Please check and try again.', 'warning')
                return redirect('/new-asset')
            
            valid_pair = next((pair for pair in data['pairs'] if pair['baseToken']['address'].lower() == address.lower()), None)
            
            if not valid_pair:
                flash('No valid trading pair found for this asset.', 'warning')
                return redirect('/new-asset')

            try:
                asset_to_add = Asset(
                    name=valid_pair['baseToken']['name'],
                    ticker=valid_pair['baseToken']['symbol'],
                    address=address,
                    price=float(valid_pair.get('priceUsd', 0))
                )
                db.session.add(asset_to_add)
                db.session.commit()
                flash(f"{asset_to_add.name} - ${asset_to_add.ticker} has been added!", "success")
                return redirect('/home')
            except SQLAlchemyError as e:
                db.session.rollback()
                app.logger.error(f"Database error: {str(e)}")
                flash('An error occurred while adding the asset. Please try again.', 'error')
                return redirect('/new-asset')

        except requests.RequestException as e:
            app.logger.error(f"API request error: {str(e)}")
            flash('Error fetching data from the API. Please check the address and try again.', 'error')
        except ValueError as e:
            app.logger.error(f"Value error: {str(e)}")
            flash('Invalid data received from the API. Please try again.', 'error')
        except Exception as e:
            app.logger.error(f"Unexpected error: {str(e)}")
            flash('An unexpected error occurred. Please try again later.', 'error')

    return render_template('new-asset.html', form=form)

##############################################################################
# Update Prices

@app.route('/update-prices', methods=["GET"])
def update_prices():

    if not g.user:
        flash("You must be logged in to add a new asset.", "warning")
        return redirect('/login')
    
    user_assets = UserAsset.query.filter_by(user_id=g.user.id).all()
    assetsToUpdate = [user_asset.asset.address for user_asset in user_assets]

    stringForURL = ",".join(assetsToUpdate)
    url = 'https://api.dexscreener.com/latest/dex/tokens/'
    urlAPI = url + stringForURL

    try:
        resp = requests.get(urlAPI, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        flash(f'Error fetching data: {str(e)}', 'error')
        return redirect('/homepage')

    data = resp.json()
    print(data)
    
    if 'pairs' not in data:
        flash('Invalid API response: "pairs" key not found.', 'error')
        return redirect('/homepage')

    # Iterate over the pairs and update asset prices
    for pair in data.get('pairs', []):
        try:
            baseTokenAddress = pair['baseToken']['address']
            if baseTokenAddress in assetsToUpdate:
                user_asset_to_update = next((ua for ua in user_assets if ua.asset.address == baseTokenAddress), None)
                if user_asset_to_update:
                    user_asset_to_update.asset.price = float(pair['priceUsd'])
        except (KeyError, ValueError) as e:
            flash(f'Error processing pair data: {str(e)}', 'warning')
            continue

    try:
        db.session.commit()
    except SQLAlchemyError as e:
        db.session.rollback()
        flash(f'Error updating database: {str(e)}', 'error')
        return redirect('/homepage')

    return redirect('/home')

