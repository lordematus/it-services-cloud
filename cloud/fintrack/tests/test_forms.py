from decimal import Decimal

from django.db.models import TextChoices
from django.test import TestCase
from django.utils import timezone
from faker import Faker
from model_bakery import baker

from fintrack.forms import (
    BankAccountCreateForm,
    BankAccountInflowForm,
    BankAccountOutflowForm,
    BankAccountTransactionForm,
    BankAccountUpdateForm,
    BTCSwapForm,
)
from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BankTransactionStatus,
    BTCSwap,
)

fake = Faker()


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BTC_SWAP = "fintrack.tests.btc_swap"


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
        self.assertIsNotNone(account.pk)
        self.assertTrue(
            BankAccount.objects.filter(pk=account.pk, profile=self.profile, name=self.name).exists()
        )


class BankAccountUpdateFormTest(TestCase):
    def test_valid_form(self):
        account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        new_name = fake.word()
        form = BankAccountUpdateForm(data={"name": new_name}, instance=account)
        self.assertTrue(form.is_valid(), form.errors)
        updated = form.save()
        self.assertEqual(updated.name, new_name)


class BankAccountInflowFormTest(TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.account.profile.user
        self.data = {
            "account": self.account.pk,
            "amount": Decimal("10.00"),
            "description": "salary",
            "timestamp": timezone.now(),
        }

    def test_valid_form(self):
        form = BankAccountInflowForm(data=self.data, user=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        inflow = form.save()
        self.assertEqual(inflow.account, self.account)
        self.assertTrue(BankAccountInflow.objects.filter(pk=inflow.pk).exists())

    def test_rejects_other_users_account(self):
        data = {**self.data, "account": self.other_account.pk}
        form = BankAccountInflowForm(data=data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("account", form.errors)

    def test_account_queryset_limited_to_user(self):
        form = BankAccountInflowForm(user=self.user)
        self.assertIn(self.account, form.fields["account"].queryset)
        self.assertNotIn(self.other_account, form.fields["account"].queryset)


class BankAccountOutflowFormTest(TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.account.profile.user
        self.data = {
            "account": self.account.pk,
            "amount": Decimal("5.00"),
            "description": "rent",
            "timestamp": timezone.now(),
        }

    def test_valid_form(self):
        form = BankAccountOutflowForm(data=self.data, user=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        outflow = form.save()
        self.assertEqual(outflow.account, self.account)
        self.assertTrue(BankAccountOutflow.objects.filter(pk=outflow.pk).exists())

    def test_rejects_other_users_account(self):
        data = {**self.data, "account": self.other_account.pk}
        form = BankAccountOutflowForm(data=data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("account", form.errors)

    def test_account_queryset_limited_to_user(self):
        form = BankAccountOutflowForm(user=self.user)
        self.assertIn(self.account, form.fields["account"].queryset)
        self.assertNotIn(self.other_account, form.fields["account"].queryset)


class BankAccountTransactionFormTest(TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.origin = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.destination = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.profile.user
        self.data = {
            "origin": self.origin.pk,
            "destination": self.destination.pk,
            "status": BankTransactionStatus.PENDING,
            "amount": Decimal("25.00"),
            "description": "transfer",
            "timestamp": timezone.now(),
        }

    def test_valid_form(self):
        form = BankAccountTransactionForm(data=self.data, user=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        transaction = form.save()
        self.assertEqual(transaction.origin, self.origin)
        self.assertEqual(transaction.destination, self.destination)
        self.assertTrue(BankAccountTransaction.objects.filter(pk=transaction.pk).exists())

    def test_rejects_other_users_origin(self):
        data = {**self.data, "origin": self.other_account.pk}
        form = BankAccountTransactionForm(data=data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("origin", form.errors)

    def test_rejects_other_users_destination(self):
        data = {**self.data, "destination": self.other_account.pk}
        form = BankAccountTransactionForm(data=data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("destination", form.errors)

    def test_account_queryset_limited_to_user(self):
        form = BankAccountTransactionForm(user=self.user)
        self.assertIn(self.origin, form.fields["origin"].queryset)
        self.assertIn(self.destination, form.fields["destination"].queryset)
        self.assertNotIn(self.other_account, form.fields["origin"].queryset)
        self.assertNotIn(self.other_account, form.fields["destination"].queryset)


class BTCSwapFormTest(TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.user = self.profile.user
        self.data = {
            "timestamp": timezone.now(),
            "eur": Decimal("1000.00"),
            "eur_usd_fee": Decimal("2.50"),
            "usd": Decimal("1080.00"),
            "usd_btc_fee": Decimal("5.00"),
            "btc": Decimal("0.01234567"),
            "transaction_hash": "a" * 64,
            "order_id": "order-" + "a" * 10,
        }

    def test_requires_user(self):
        with self.assertRaises(TypeError):
            BTCSwapForm(data=self.data)

    def test_valid_form(self):
        form = BTCSwapForm(data=self.data, user=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        swap = form.save()
        self.assertEqual(swap.profile, self.profile)
        self.assertEqual(swap.eur, self.data["eur"])
        self.assertEqual(swap.btc, self.data["btc"])
        self.assertEqual(swap.transaction_hash, self.data["transaction_hash"])
        self.assertEqual(swap.order_id, self.data["order_id"])
        self.assertTrue(BTCSwap.objects.filter(pk=swap.pk).exists())

    def test_update_keeps_profile(self):
        swap = baker.make_recipe(Recipe.BTC_SWAP, profile=self.profile)
        data = {
            "timestamp": swap.timestamp,
            "eur": Decimal("2000.00"),
            "eur_usd_fee": swap.eur_usd_fee,
            "usd": swap.usd,
            "usd_btc_fee": swap.usd_btc_fee,
            "btc": swap.btc,
            "transaction_hash": swap.transaction_hash,
            "order_id": swap.order_id,
        }
        form = BTCSwapForm(data=data, user=self.user, instance=swap)
        self.assertTrue(form.is_valid(), form.errors)
        updated = form.save()
        self.assertEqual(updated.profile, self.profile)
        self.assertEqual(updated.eur, Decimal("2000.00"))
