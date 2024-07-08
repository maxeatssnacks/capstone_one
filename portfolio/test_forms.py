import unittest
from forms import NewAssetForm, EditAssetForm, NewUserForm, LoginForm, UserAssetForm
from wtforms.validators import ValidationError

class TestForms(unittest.TestCase):
    def test_new_asset_form_validation(self):
        form = NewAssetForm()
        form.address.data = "0x123456789"
        self.assertTrue(form.validate())

    def test_edit_asset_form_validation(self):
        form = EditAssetForm()
        form.amount.data = 100
        self.assertTrue(form.validate())

        form.amount.data = -1
        self.assertFalse(form.validate())

    def test_new_user_form_validation(self):
        form = NewUserForm()
        form.username.data = "testuser"
        form.email.data = "test@test.com"
        form.password.data = "password123"
        self.assertTrue(form.validate())

        form.username.data = "te"  # Too short
        self.assertFalse(form.validate())

    def test_login_form_validation(self):
        form = LoginForm()
        form.username.data = "testuser"
        form.password.data = "password123"
        self.assertTrue(form.validate())

        form.password.data = "pass"  # Too short
        self.assertFalse(form.validate())

    def test_user_asset_form_validation(self):
        form = UserAssetForm()
        form.asset.choices = [(1, "Test Asset")]
        form.asset.data = "1"
        form.amount.data = 100
        self.assertTrue(form.validate())

        form.amount.data = -1
        self.assertFalse(form.validate())

if __name__ == '__main__':
    unittest.main()