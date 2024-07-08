import unittest
from app import app, db
from models import User, Asset, UserAsset

class TestTemplates(unittest.TestCase):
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

    def test_home_anon_template(self):
        with captured_templates(app) as templates:
            response = self.client.get('/home-anon')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'home-anon.html')

    def test_home_template_logged_in(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        with captured_templates(app) as templates:
            response = self.client.get('/home')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'home.html')
            self.assertIn('form', context)
            self.assertIn('assets', context)
            self.assertIn('total', context)

    def test_signup_template(self):
        with captured_templates(app) as templates:
            response = self.client.get('/signup')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'signup.html')
            self.assertIn('form', context)

    def test_login_template(self):
        with captured_templates(app) as templates:
            response = self.client.get('/login')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'login.html')
            self.assertIn('form', context)

    def test_new_asset_template(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        with captured_templates(app) as templates:
            response = self.client.get('/new-asset')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'new-asset.html')
            self.assertIn('form', context)

    def test_edit_asset_template(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        with self.client.session_transaction() as session:
            session['curr_user'] = user.id

        with captured_templates(app) as templates:
            response = self.client.get(f'/edit-asset/{user_asset.id}')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(templates), 1)
            template, context = templates[0]
            self.assertEqual(template.name, 'edit-asset.html')
            self.assertIn('form', context)

if __name__ == '__main__':
    unittest.main()