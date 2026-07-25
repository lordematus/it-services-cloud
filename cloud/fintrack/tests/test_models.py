from datetime import timedelta
from decimal import Decimal

from django.db.utils import IntegrityError
from django.test import TestCase
from django.utils import timezone
from model_bakery import baker

from fintrack.models import BankAccount, BankTransactionStatus


class BankAccountTest(TestCase):
    def setUp(self):
        self.recipe = "fintrack.tests.bank_account"

    def test_unique_constraint_profile_and_name(self):
        account = baker.make_recipe(self.recipe)
        with self.assertRaises(IntegrityError):
            baker.make_recipe(self.recipe, profile=account.profile, name=account.name)


class BankAccountQuerySetTest(TestCase):
    def setUp(self):
        self.recipe = "fintrack.tests.bank_transaction"
        profile = baker.make_recipe("fintrack.tests.profile")
        self.account_a = baker.make_recipe(
            "fintrack.tests.bank_account", profile=profile, name="A"
        )
        self.account_b = baker.make_recipe(
            "fintrack.tests.bank_account", profile=profile, name="B"
        )

    def test_balance_with_no_transactions(self):
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal(0))

    def test_balance_with_incoming_transactions(self):
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("100.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("50.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("150.00"))

    def test_balance_with_outgoing_transactions(self):
        baker.make_recipe(
            self.recipe,
            origin=self.account_a,
            destination=self.account_b,
            amount=Decimal("75.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("-75.00"))

    def test_balance_with_incoming_and_outgoing(self):
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("200.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_a,
            destination=self.account_b,
            amount=Decimal("80.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("120.00"))

    def test_balance_excludes_pending_by_default(self):
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("100.00"),
            status=BankTransactionStatus.PENDING,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("50.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("50.00"))

    def test_balance_with_custom_statuses(self):
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("100.00"),
            status=BankTransactionStatus.PENDING,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("50.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = (
            BankAccount.objects.balance(
                statuses=[BankTransactionStatus.PENDING],
            )
            .get(pk=self.account_a.pk)
            .balance
        )
        self.assertEqual(balance, Decimal("100.00"))

    def test_balance_with_timestamp_filter(self):
        now = timezone.now()
        yesterday = now - timedelta(days=1)
        tomorrow = now + timedelta(days=1)

        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("100.00"),
            status=BankTransactionStatus.COMPLETED,
            timestamp=yesterday,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("200.00"),
            status=BankTransactionStatus.COMPLETED,
            timestamp=tomorrow,
        )
        balance = (
            BankAccount.objects.balance(timestamp=now).get(pk=self.account_a.pk).balance
        )
        self.assertEqual(balance, Decimal("100.00"))

    def test_balance_with_inflow(self):
        baker.make_recipe(
            "fintrack.tests.inflow",
            account=self.account_a,
            amount=Decimal("500.00"),
        )
        baker.make_recipe(
            "fintrack.tests.inflow",
            account=self.account_a,
            amount=Decimal("300.00"),
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("800.00"))

    def test_balance_with_outflow(self):
        baker.make_recipe(
            "fintrack.tests.outflow",
            account=self.account_a,
            amount=Decimal("150.00"),
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("-150.00"))

    def test_balance_with_inflow_outflow_and_transactions(self):
        baker.make_recipe(
            "fintrack.tests.inflow",
            account=self.account_a,
            amount=Decimal("1000.00"),
        )
        baker.make_recipe(
            "fintrack.tests.outflow",
            account=self.account_a,
            amount=Decimal("200.00"),
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_b,
            destination=self.account_a,
            amount=Decimal("300.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        baker.make_recipe(
            self.recipe,
            origin=self.account_a,
            destination=self.account_b,
            amount=Decimal("100.00"),
            status=BankTransactionStatus.COMPLETED,
        )
        balance = BankAccount.objects.balance().get(pk=self.account_a.pk).balance
        self.assertEqual(balance, Decimal("1000.00"))

    def test_balance_inflow_outflow_with_timestamp_filter(self):
        now = timezone.now()
        yesterday = now - timedelta(days=1)
        tomorrow = now + timedelta(days=1)

        baker.make_recipe(
            "fintrack.tests.inflow",
            account=self.account_a,
            amount=Decimal("500.00"),
            timestamp=yesterday,
        )
        baker.make_recipe(
            "fintrack.tests.inflow",
            account=self.account_a,
            amount=Decimal("700.00"),
            timestamp=tomorrow,
        )
        baker.make_recipe(
            "fintrack.tests.outflow",
            account=self.account_a,
            amount=Decimal("100.00"),
            timestamp=yesterday,
        )
        baker.make_recipe(
            "fintrack.tests.outflow",
            account=self.account_a,
            amount=Decimal("900.00"),
            timestamp=tomorrow,
        )
        balance = (
            BankAccount.objects.balance(timestamp=now).get(pk=self.account_a.pk).balance
        )
        self.assertEqual(balance, Decimal("400.00"))
