from decimal import Decimal

from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse_lazy
from django.utils import timezone
from model_bakery import baker

from fintrack.forms import BankAccountOutflowForm
from fintrack.models import BankAccountOutflow
from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.bank_account import ContextObjectName, TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BANK_ACCOUNT_OUTFLOW = "fintrack.tests.bank_account_outflow"


class BankAccountOutflowListViewTest(FinTrackViewTestMixin, TestCase):
    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST)

    def test_list_displays_user_outflows_only(self):
        outflow1 = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        outflow2 = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)

        with self.subTest("user1 sees outflow1 but not outflow2"):
            self.client.force_login(outflow1.account.profile.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_LIST)
            outflows = response.context[ContextObjectName.BANK_ACCOUNT_OUTFLOW_LIST]
            self.assertIn(outflow1, outflows)
            self.assertNotIn(outflow2, outflows)

        with self.subTest("user2 sees outflow2 but not outflow1"):
            self.client.force_login(outflow2.account.profile.user)
            response = self.client.get(reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST))
            self.assertEqual(response.status_code, 200)
            outflows = response.context[ContextObjectName.BANK_ACCOUNT_OUTFLOW_LIST]
            self.assertIn(outflow2, outflows)
            self.assertNotIn(outflow1, outflows)


class BankAccountOutflowCreateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.user = self.account.profile.user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_CREATE)
        self.valid_data = {
            "account": self.account.pk,
            "amount": Decimal("15.00"),
            "description": "rent",
            "timestamp": timezone.now(),
        }

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_CREATE)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_FORM)
        form = response.context["form"]
        self.assertIsInstance(form, BankAccountOutflowForm)
        self.assertIn(self.account, form.fields["account"].queryset)
        self.assertNotIn(self.other_account, form.fields["account"].queryset)

    def test_post_request_with_valid_data(self):
        response = self.client.post(self.url, data=self.valid_data)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST))
        self.assertTrue(
            BankAccountOutflow.objects.filter(
                account=self.account,
                amount=self.valid_data["amount"],
                description="rent",
            ).exists()
        )

    def test_post_request_with_invalid_data(self):
        response = self.client.post(self.url, data={})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_FORM)
        self.assertFalse(BankAccountOutflow.objects.exists())


class BankAccountOutflowUpdateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        self.client.force_login(self.outflow.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_UPDATE, kwargs={"pk": self.outflow.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_UPDATE, kwargs={"pk": self.outflow.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_FORM)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_OUTFLOW_DETAIL], self.outflow
        )

    def test_post_request_with_valid_data(self):
        response = self.client.post(
            self.url,
            data={
                "account": self.outflow.account.pk,
                "amount": Decimal("42.00"),
                "description": "updated",
                "timestamp": self.outflow.timestamp,
            },
        )
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST))
        self.outflow.refresh_from_db()
        self.assertEqual(self.outflow.amount, Decimal("42.00"))
        self.assertEqual(self.outflow.description, "updated")

    def test_post_request_with_invalid_data(self):
        original_amount = self.outflow.amount
        response = self.client.post(self.url, data={"amount": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_FORM)
        self.outflow.refresh_from_db()
        self.assertEqual(self.outflow.amount, original_amount)

    def test_cannot_update_other_users_outflow(self):
        other_outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        self.client.force_login(other_outflow.account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class BankAccountOutflowDeleteViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        self.client.force_login(self.outflow.account.profile.user)
        self.url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_DELETE, kwargs={"pk": self.outflow.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_DELETE, kwargs={"pk": self.outflow.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BANK_ACCOUNT_OUTFLOW_DELETE)
        self.assertEqual(
            response.context[ContextObjectName.BANK_ACCOUNT_OUTFLOW_DETAIL], self.outflow
        )

    def test_post_request_deletes_outflow(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST))
        self.assertFalse(BankAccountOutflow.objects.filter(pk=self.outflow.pk).exists())

    def test_cannot_delete_other_users_outflow(self):
        other_outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        self.client.force_login(other_outflow.account.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BankAccountOutflow.objects.filter(pk=self.outflow.pk).exists())
