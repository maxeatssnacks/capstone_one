import unittest
from app import app, db
from models import User, Asset, UserAsset

class TestRoutes(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_home_route_logged_out(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/home-anon', response.location)

    def test_home_route_logged_in(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/home', response.location)

    def test_signup_route(self):
        response = self.client.post('/signup', data={
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        user = User.query.filter_by(username='newuser').first()
        self.assertIsNotNone(user)

    def test_login_route(self):
        User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()

        response = self.client.post('/login', data={
            'username': 'testuser',
            'password': 'password'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Hello, testuser!', response.data)

    def test_new_asset_route(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.post('/new-asset', data={
            'address': '0x123456789'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        # Note: This test might fail if the API call is not mocked

    def test_update_prices_route(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.get('/update-prices', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        # Note: This test might fail if the API call is not mocked

    def test_home_anon_route(self):
        response = self.client.get('/home-anon')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Port Tracka', response.data)
        self.assertIn(b'Start Tracking Now', response.data)

    def test_signup_route_get(self):
        response = self.client.get('/signup')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Start Tracking Now', response.data)

    def test_login_route_get(self):
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Log In', response.data)

    def test_home_route_logged_in_content(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.get('/home')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Crypto Port Tracka', response.data)
        self.assertIn(b'Total Portfolio Value', response.data)
        self.assertIn(b'Test Coin', response.data)

    def test_new_asset_route_get(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.get('/new-asset')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Add an Asset', response.data)

    def test_edit_asset_route_get(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.get(f'/edit-asset/{user_asset.id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Edit an Asset', response.data)

    def test_new_asset_route_post(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        # This test might need to be adjusted based on how your API call is mocked
        response = self.client.post('/new-asset', data={
            'address': '0x123456789'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        # Check for success message or redirect location

    def test_edit_asset_route_post(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        response = self.client.post(f'/edit-asset/{user_asset.id}', data={
            'amount': 200
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        # Check if the amount was updated
        updated_user_asset = UserAsset.query.get(user_asset.id)
        self.assertEqual(updated_user_asset.amount, 200)

if __name__ == '__main__':
    unittest.main()