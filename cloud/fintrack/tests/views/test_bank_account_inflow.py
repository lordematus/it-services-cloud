from decimal import Decimal

from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse_lazy
from django.utils import timezone
from model_bakery import baker

from fintrack.forms import BankAccountInflowForm
from fintrack.models import BankAccountInflow
from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.bank_account import ContextObjectName, TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BANK_ACCOUNT_INFLOW = "fintrack.tests.bank_account_inflow"


class BankAccountInflowListViewTest(FinTrackViewTestMixin, TestCase):
    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST)

    def test_list_displays_user_inflows_only(self):
        inflow1 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        inflow2 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)

        with self.subTest("user1 sees inflow1 but not inflow2"):
            self.client.force_login(inflow1.account.profile.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_LIST)
            inflows = response.context[ContextObjectName.BANK_ACCOUNT_INFLOW_LIST]
            self.assertIn(inflow1, inflows)
            self.assertNotIn(inflow2, inflows)

        with self.subTest("user2 sees inflow2 but not inflow1"):
            self.client.force_login(inflow2.account.profile.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST))
            self.assertEqual(response.status_code, 200)
            inflows = response.context[ContextObjectName.BANK_ACCOUNT_INFLOW_LIST]
            self.assertIn(inflow2, inflows)
            self.assertNotIn(inflow1, inflows)


class BankAccountInflowCreateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.account.profile.user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_CREATE)
        self.valid_data = {
            "account": self.account.pk,
            "amount": Decimal("10.00"),
            "description": "salary",
            "timestamp": timezone.now(),
        }

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_CREATE)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_FORM)
        form = response.context["form"]
        self.assertIsInstance(form, BankAccountInflowForm)
        self.assertIn(self.account, form.fields["account"].queryset)
        self.assertNotIn(self.other_account, form.fields["account"].queryset)

    def test_post_request_with_valid_data(self):
        response = self.client.post(self.url, data=self.valid_data)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST))
        self.assertTrue(
            BankAccountInflow.objects.filter(
                account=self.account,
                amount=self.valid_data["amount"],
                description="salary",
            ).exists()
        )

    def test_post_request_with_invalid_data(self):
        response = self.client.post(self.url, data={})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_FORM)
        self.assertFalse(BankAccountInflow.objects.exists())


class BankAccountInflowUpdateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        self.client.force_login(self.inflow.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_UPDATE, kwargs={"pk": self.inflow.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_UPDATE, kwargs={"pk": self.inflow.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_FORM)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_INFLOW_DETAIL], self.inflow
        )

    def test_post_request_with_valid_data(self):
        response = self.client.post(
            self.url,
            data={
                "account": self.inflow.account.pk,
                "amount": Decimal("99.50"),
                "description": "updated",
                "timestamp": self.inflow.timestamp,
            },
        )
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST))
        self.inflow.refresh_from_db()
        self.assertEqual(self.inflow.amount, Decimal("99.50"))
        self.assertEqual(self.inflow.description, "updated")

    def test_post_request_with_invalid_data(self):
        original_amount = self.inflow.amount
        response = self.client.post(self.url, data={"amount": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_FORM)
        self.inflow.refresh_from_db()
        self.assertEqual(self.inflow.amount, original_amount)

    def test_cannot_update_other_users_inflow(self):
        other_inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        self.client.force_login(other_inflow.account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class BankAccountInflowDeleteViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        self.client.force_login(self.inflow.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_DELETE, kwargs={"pk": self.inflow.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_DELETE, kwargs={"pk": self.inflow.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_INFLOW_DELETE)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_INFLOW_DETAIL], self.inflow
        )

    def test_post_request_deletes_inflow(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST))
        self.assertFalse(BankAccountInflow.objects.filter(pk=self.inflow.pk).exists())

    def test_cannot_delete_other_users_inflow(self):
        other_inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        self.client.force_login(other_inflow.account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BankAccountInflow.objects.filter(pk=self.inflow.pk).exists())
