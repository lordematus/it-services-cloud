from decimal import Decimal

from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse_lazy
from django.utils import timezone
from model_bakery import baker

from fintrack.forms import BankAccountTransactionForm
from fintrack.models import BankAccountTransaction, BankTransactionStatus
from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.bank_account import ContextObjectName, TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BANK_ACCOUNT_TRANSACTION_COMPLETED = "fintrack.tests.bank_account_transaction_completed"


class BankAccountTransactionListViewTest(FinTrackViewTestMixin, TestCase):
    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST)

    def test_list_displays_user_transactions_only(self):
        profile1 = baker.make_recipe(Recipe.PROFILE)
        account1a = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile1)
        account1b = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile1)
        transaction1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=account1a,
            destination=account1b,
        )

        profile2 = baker.make_recipe(Recipe.PROFILE)
        account2a = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile2)
        account2b = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile2)
        transaction2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=account2a,
            destination=account2b,
        )

        with self.subTest("user1 sees transaction1 but not transaction2"):
            self.client.force_login(profile1.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_LIST)
            transactions = response.context[ContextObjectName.BANK_ACCOUNT_TRANSACTION_LIST]
            self.assertIn(transaction1, transactions)
            self.assertNotIn(transaction2, transactions)

        with self.subTest("user2 sees transaction2 but not transaction1"):
            self.client.force_login(profile2.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST))
            transactions = response.context[ContextObjectName.BANK_ACCOUNT_TRANSACTION_LIST]
            self.assertIn(transaction2, transactions)
            self.assertNotIn(transaction1, transactions)


class BankAccountTransactionCreateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.origin = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.destination = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.profile.user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_CREATE)
        self.valid_data = {
            "origin": self.origin.pk,
            "destination": self.destination.pk,
            "status": BankTransactionStatus.PENDING,
            "amount": Decimal("25.00"),
            "description": "transfer",
            "timestamp": timezone.now(),
        }

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_CREATE)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_FORM)
        form = response.context["form"]
        self.assertIsInstance(form, BankAccountTransactionForm)
        self.assertIn(self.origin, form.fields["origin"].queryset)
        self.assertIn(self.destination, form.fields["destination"].queryset)
        self.assertNotIn(self.other_account, form.fields["origin"].queryset)
        self.assertNotIn(self.other_account, form.fields["destination"].queryset)

    def test_post_request_with_valid_data(self):
        response = self.client.post(self.url, data=self.valid_data)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST))
        self.assertTrue(
            BankAccountTransaction.objects.filter(
                origin=self.origin,
                destination=self.destination,
                amount=self.valid_data["amount"],
                description="transfer",
            ).exists()
        )

    def test_post_request_with_invalid_data(self):
        response = self.client.post(self.url, data={})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_FORM)
        self.assertFalse(BankAccountTransaction.objects.exists())


class BankAccountTransactionUpdateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.origin = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.destination = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.transaction = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.origin,
            destination=self.destination,
        )
        self.client.force_login(self.profile.user)
        self.url = reverse_lazy(
            URLName.BANK_ACCOUNT_TRANSACTION_UPDATE, kwargs={"pk": self.transaction.pk}
        )

    def get_access_control_test_url(self):
        return reverse_lazy(
            URLName.BANK_ACCOUNT_TRANSACTION_UPDATE, kwargs={"pk": self.transaction.pk}
        )

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_FORM)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_TRANSACTION_DETAIL],
            self.transaction,
        )

    def test_post_request_with_valid_data(self):
        response = self.client.post(
            self.url,
            data={
                "origin": self.origin.pk,
                "destination": self.destination.pk,
                "status": BankTransactionStatus.COMPLETED,
                "amount": Decimal("77.00"),
                "description": "updated",
                "timestamp": self.transaction.timestamp,
            },
        )
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST))
        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.amount, Decimal("77.00"))
        self.assertEqual(self.transaction.description, "updated")

    def test_post_request_with_invalid_data(self):
        original_amount = self.transaction.amount
        response = self.client.post(self.url, data={"amount": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_FORM)
        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.amount, original_amount)

    def test_cannot_update_other_users_transaction(self):
        other_transaction = baker.make_recipe(Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED)
        self.client.force_login(other_transaction.origin.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class BankAccountTransactionDeleteViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.origin = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.destination = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.transaction = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.origin,
            destination=self.destination,
        )
        self.client.force_login(self.profile.user)
        self.url = reverse_lazy(
            URLName.BANK_ACCOUNT_TRANSACTION_DELETE, kwargs={"pk": self.transaction.pk}
        )

    def get_access_control_test_url(self):
        return reverse_lazy(
            URLName.BANK_ACCOUNT_TRANSACTION_DELETE, kwargs={"pk": self.transaction.pk}
        )

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_TRANSACTION_DELETE)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_TRANSACTION_DETAIL],
            self.transaction,
        )

    def test_post_request_deletes_transaction(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST))
        self.assertFalse(BankAccountTransaction.objects.filter(pk=self.transaction.pk).exists())

    def test_cannot_delete_other_users_transaction(self):
        other_transaction = baker.make_recipe(Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED)
        self.client.force_login(other_transaction.origin.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BankAccountTransaction.objects.filter(pk=self.transaction.pk).exists())
