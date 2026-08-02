from django.db.models import TextChoices
from django.test import TestCase
from faker import Faker
from model_bakery import baker

from fintrack.forms import BankAccountCreateForm

fake = Faker()


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"


class BankAccountCreateFormTest(TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.name = fake.word()

    def test_valid_form(self):
        form = BankAccountCreateForm(data={"name": self.name})
        self.assertTrue(form.is_valid(), form.errors)

        account = form.save(user=self.profile.user)
        self.assertEqual(account.profile, self.profile)
        self.assertEqual(account.name, self.name)
