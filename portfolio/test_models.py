import unittest
from models import db, User, Asset, UserAsset
from app import app

class TestModels(unittest.TestCase):
    def setUp(self):
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['TESTING'] = True
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        db.session.commit()
        self.assertIsNotNone(user.id)
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@test.com")

    def test_asset_creation(self):
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        self.assertIsNotNone(asset.id)
        self.assertEqual(asset.name, "Test Coin")
        self.assertEqual(asset.ticker, "TST")
        self.assertEqual(asset.address, "0x123456789")

    def test_user_asset_relationship(self):
        user = User.signup("testuser", "test@test.com", "password", "")
        asset = Asset.create_asset("Test Coin", "TST", "0x123456789")
        user_asset = UserAsset(user_id=user.id, asset_id=asset.id, amount=100)
        db.session.add(user_asset)
        db.session.commit()

        self.assertEqual(user_asset.user, user)
        self.assertEqual(user_asset.asset, asset)
        self.assertEqual(user_asset.amount, 100)

if __name__ == '__main__':
    unittest.main()