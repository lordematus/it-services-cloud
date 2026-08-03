from decimal import Decimal
from unittest.mock import patch

from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse_lazy
from model_bakery import baker

from fintrack.forms import BankAccountCreateForm
from fintrack.models import BankAccount
from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.bank_account import ContextObjectName, TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BANK_ACCOUNT_INFLOW = "fintrack.tests.bank_account_inflow"
    BANK_ACCOUNT_TRANSACTION_COMPLETED = "fintrack.tests.bank_account_transaction_completed"
    BANK_ACCOUNT_TRANSACTION_PENDING = "fintrack.tests.bank_account_transaction_pending"


class BankAccountListViewTest(FinTrackViewTestMixin, TestCase):
    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_LIST)

    def test_list_displays_user_accounts_with_balance(self):
        account1 = baker.make_recipe(Recipe.BANK_ACCOUNT)
        account2 = baker.make_recipe(Recipe.BANK_ACCOUNT)

        with self.subTest("user1 sees account1 but not account2"):
            self.client.force_login(account1.profile.user)
            self.url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(TemplateName.BANK_ACCOUNT_LIST)

            accounts = response.context[ContextObjectName.BANK_ACCOUNT_LIST]
            self.assertIn(account1, accounts)
            self.assertNotIn(account2, accounts)

        with self.subTest("user2 sees account2 but not account1"):
            self.client.force_login(account2.profile.user)
            self.url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(TemplateName.BANK_ACCOUNT_LIST)

            accounts = response.context[ContextObjectName.BANK_ACCOUNT_LIST]
            self.assertIn(account2, accounts)
            self.assertNotIn(account1, accounts)

    def test_total_balance_is_zero_when_no_accounts(self):
        user = baker.make_recipe(Recipe.PROFILE).user
        self.client.force_login(user)
        response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_LIST))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_balance"], Decimal(0))

    def test_list_balances_and_total_balance(self):
        profile = baker.make_recipe(Recipe.PROFILE)
        account1 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)
        account2 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)
        other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)

        inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW, account=account1)
        transfer = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=account1,
            destination=account2,
        )
        baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW, account=other_account)

        self.client.force_login(profile.user)
        response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_LIST))
        self.assertEqual(response.status_code, 200)

        accounts = {
            account.pk: account for account in response.context[ContextObjectName.BANK_ACCOUNT_LIST]
        }
        self.assertEqual(accounts[account1.pk].balance, inflow.amount - transfer.amount)
        self.assertEqual(accounts[account2.pk].balance, transfer.amount)
        self.assertEqual(
            response.context["total_balance"],
            accounts[account1.pk].balance + accounts[account2.pk].balance,
        )
        self.assertNotIn(other_account.pk, accounts)

    def test_pending_transactions_do_not_affect_list_balances(self):
        profile = baker.make_recipe(Recipe.PROFILE)
        account1 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)
        account2 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)
        baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_PENDING,
            origin=account1,
            destination=account2,
        )

        self.client.force_login(profile.user)
        response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_LIST))
        accounts = list(response.context[ContextObjectName.BANK_ACCOUNT_LIST])
        self.assertEqual(accounts[0].balance, Decimal(0))
        self.assertEqual(accounts[1].balance, Decimal(0))
        self.assertEqual(response.context["total_balance"], Decimal(0))


class BankAccountCreateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.user = baker.make_recipe(Recipe.PROFILE).user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_CREATE)

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_CREATE)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_FORM)
        self.assertIsInstance(response.context["form"], BankAccountCreateForm)

    @patch.object(BankAccountCreateForm, "save")
    @patch.object(BankAccountCreateForm, "is_valid", return_value=True)
    def test_post_request_with_valid_form(self, is_valid, save):
        save.return_value = baker.prepare_recipe(Recipe.BANK_ACCOUNT)
        response = self.client.post(self.url, data={})
        is_valid.assert_called_once()
        save.assert_called_once_with(user=self.user)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_LIST))

    @patch.object(BankAccountCreateForm, "is_valid", return_value=False)
    def test_post_request_with_invalid_form(self, is_valid):
        response = self.client.post(self.url, data={})
        is_valid.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_FORM)


class BankAccountUpdateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.client.force_login(self.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_UPDATE, kwargs={"pk": self.account.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_UPDATE, kwargs={"pk": self.account.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_FORM)
        self.assertEqual(response.context[ContextObjectName.BANK_ACCOUNT_DETAIL], self.account)

    def test_post_request_with_valid_data(self):
        new_name = "Updated Account"
        response = self.client.post(self.url, data={"name": new_name})
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_LIST))
        self.account.refresh_from_db()
        self.assertEqual(self.account.name, new_name)

    def test_post_request_with_invalid_data(self):
        original_name = self.account.name
        response = self.client.post(self.url, data={"name": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_FORM)
        self.account.refresh_from_db()
        self.assertEqual(self.account.name, original_name)

    def test_cannot_update_other_users_account(self):
        other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.client.force_login(other_account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class BankAccountDeleteViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.client.force_login(self.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_DELETE, kwargs={"pk": self.account.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_DELETE, kwargs={"pk": self.account.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_DELETE)
        self.assertEqual(response.context[ContextObjectName.BANK_ACCOUNT_DETAIL], self.account)

    def test_post_request_deletes_account(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_LIST))
        self.assertFalse(BankAccount.objects.filter(pk=self.account.pk).exists())

    def test_cannot_delete_other_users_account(self):
        other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.client.force_login(other_account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BankAccount.objects.filter(pk=self.account.pk).exists())
