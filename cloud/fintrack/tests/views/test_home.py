from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse, reverse_lazy
from model_bakery import baker

from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.home import TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"


class HomeViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.user = baker.make_recipe(Recipe.PROFILE).user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.HOME)

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.HOME)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.HOME)
        self.assertContains(response, reverse("fintrack:bank-account-list"))
        self.assertContains(response, reverse("fintrack:bank-account-inflow-list"))
        self.assertContains(response, reverse("fintrack:bank-account-outflow-list"))
        self.assertContains(response, reverse("fintrack:bank-account-transaction-list"))
        self.assertContains(response, reverse("fintrack:btc-swap-list"))
