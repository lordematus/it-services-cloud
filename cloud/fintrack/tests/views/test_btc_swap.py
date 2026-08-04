from decimal import Decimal

from django.db.models import TextChoices
from django.test import TestCase
from django.urls import reverse_lazy
from django.utils import timezone
from model_bakery import baker

from fintrack.forms import BTCSwapForm
from fintrack.models import BTCSwap
from fintrack.tests.views import FinTrackViewTestMixin
from fintrack.views.btc_swap import ContextObjectName, TemplateName, URLName


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BTC_SWAP = "fintrack.tests.btc_swap"


class BTCSwapListViewTest(FinTrackViewTestMixin, TestCase):
    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BTC_SWAP_LIST)

    def test_list_displays_user_swaps_only(self):
        swap1 = baker.make_recipe(Recipe.BTC_SWAP)
        swap2 = baker.make_recipe(Recipe.BTC_SWAP)

        with self.subTest("user1 sees swap1 but not swap2"):
            self.client.force_login(swap1.profile.user)
            response = self.client.get(reverse_lazy(URLName.BTC_SWAP_LIST))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, TemplateName.BTC_SWAP_LIST)
            swaps = response.context[ContextObjectName.BTC_SWAP_LIST]
            self.assertIn(swap1, swaps)
            self.assertNotIn(swap2, swaps)

        with self.subTest("user2 sees swap2 but not swap1"):
            self.client.force_login(swap2.profile.user)
            response = self.client.get(reverse_lazy(URLName.BTC_SWAP_LIST))
            self.assertEqual(response.status_code, 200)
            swaps = response.context[ContextObjectName.BTC_SWAP_LIST]
            self.assertIn(swap2, swaps)
            self.assertNotIn(swap1, swaps)


class BTCSwapCreateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.user = self.profile.user
        self.client.force_login(self.user)
        self.url = reverse_lazy(URLName.BTC_SWAP_CREATE)
        self.valid_data = {
            "timestamp": timezone.now(),
            "eur": Decimal("1000.00"),
            "eur_usd_fee": Decimal("2.50"),
            "usd": Decimal("1080.00"),
            "usd_btc_fee": Decimal("5.00"),
            "btc": Decimal("0.01234567"),
            "transaction_hash": "b" * 64,
            "order_id": "order-create-1",
        }

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BTC_SWAP_CREATE)

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BTC_SWAP_FORM)
        self.assertIsInstance(response.context["form"], BTCSwapForm)

    def test_post_request_with_valid_data(self):
        response = self.client.post(self.url, data=self.valid_data)
        self.assertRedirects(response, reverse_lazy(URLName.BTC_SWAP_LIST))
        self.assertTrue(
            BTCSwap.objects.filter(
                profile=self.profile,
                transaction_hash=self.valid_data["transaction_hash"],
                eur=self.valid_data["eur"],
            ).exists()
        )

    def test_post_request_with_invalid_data(self):
        response = self.client.post(self.url, data={})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BTC_SWAP_FORM)
        self.assertFalse(BTCSwap.objects.exists())


class BTCSwapUpdateViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.swap = baker.make_recipe(Recipe.BTC_SWAP)
        self.client.force_login(self.swap.profile.user)
        self.url = reverse_lazy(URLName.BTC_SWAP_UPDATE, kwargs={"pk": self.swap.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BTC_SWAP_UPDATE, kwargs={"pk": self.swap.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BTC_SWAP_FORM)
        self.assertEqual(response.context[ContextObjectName.BTC_SWAP_DETAIL], self.swap)

    def test_post_request_with_valid_data(self):
        response = self.client.post(
            self.url,
            data={
                "timestamp": self.swap.timestamp,
                "eur": Decimal("2500.00"),
                "eur_usd_fee": self.swap.eur_usd_fee,
                "usd": self.swap.usd,
                "usd_btc_fee": self.swap.usd_btc_fee,
                "btc": self.swap.btc,
                "transaction_hash": self.swap.transaction_hash,
                "order_id": self.swap.order_id,
            },
        )
        self.assertRedirects(response, reverse_lazy(URLName.BTC_SWAP_LIST))
        self.swap.refresh_from_db()
        self.assertEqual(self.swap.eur, Decimal("2500.00"))

    def test_post_request_with_invalid_data(self):
        original_eur = self.swap.eur
        response = self.client.post(self.url, data={"eur": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BTC_SWAP_FORM)
        self.swap.refresh_from_db()
        self.assertEqual(self.swap.eur, original_eur)

    def test_cannot_update_other_users_swap(self):
        other_swap = baker.make_recipe(Recipe.BTC_SWAP)
        self.client.force_login(other_swap.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class BTCSwapDeleteViewTest(FinTrackViewTestMixin, TestCase):
    def setUp(self):
        self.swap = baker.make_recipe(Recipe.BTC_SWAP)
        self.client.force_login(self.swap.profile.user)
        self.url = reverse_lazy(URLName.BTC_SWAP_DELETE, kwargs={"pk": self.swap.pk})

    def get_access_control_test_url(self):
        return reverse_lazy(URLName.BTC_SWAP_DELETE, kwargs={"pk": self.swap.pk})

    def test_get_request(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, TemplateName.BTC_SWAP_DELETE)
        self.assertEqual(response.context[ContextObjectName.BTC_SWAP_DETAIL], self.swap)

    def test_post_request_deletes_swap(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse_lazy(URLName.BTC_SWAP_LIST))
        self.assertFalse(BTCSwap.objects.filter(pk=self.swap.pk).exists())

    def test_cannot_delete_other_users_swap(self):
        other_swap = baker.make_recipe(Recipe.BTC_SWAP)
        self.client.force_login(other_swap.profile.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BTCSwap.objects.filter(pk=self.swap.pk).exists())
