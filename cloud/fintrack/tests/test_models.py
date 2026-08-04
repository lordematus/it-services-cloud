from datetime import timedelta
from decimal import Decimal

from django.db.models import TextChoices
from django.db.utils import IntegrityError
from django.test import TestCase
from django.utils import timezone
from model_bakery import baker

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BankTransactionStatus,
    BTCSwap,
)


class Recipe(TextChoices):
    PROFILE = "fintrack.tests.profile"
    BANK_ACCOUNT = "fintrack.tests.bank_account"
    BANK_ACCOUNT_TRANSACTION_COMPLETED = "fintrack.tests.bank_account_transaction_completed"
    BANK_ACCOUNT_TRANSACTION_PROCESSING = "fintrack.tests.bank_account_transaction_processing"
    BANK_ACCOUNT_TRANSACTION_PENDING = "fintrack.tests.bank_account_transaction_pending"
    BANK_ACCOUNT_INFLOW = "fintrack.tests.bank_account_inflow"
    BANK_ACCOUNT_OUTFLOW = "fintrack.tests.bank_account_outflow"
    BTC_SWAP = "fintrack.tests.btc_swap"


class BankAccountTest(TestCase):
    def test_unique_constraint_profile_and_name(self):
        account = baker.make_recipe(Recipe.BANK_ACCOUNT)
        with self.assertRaises(IntegrityError):
            baker.make_recipe(Recipe.BANK_ACCOUNT, profile=account.profile, name=account.name)


class BankAccountQuerySetTest(TestCase):
    def get_balance(self, account, timestamp=None, statuses=None):
        return (
            BankAccount.objects.with_balance(
                timestamp=timestamp,
                statuses=statuses,
            )
            .get(pk=account.pk)
            .balance
        )

    def setUp(self):
        self.account1 = baker.make_recipe(Recipe.BANK_ACCOUNT)
        self.account2 = baker.make_recipe(Recipe.BANK_ACCOUNT)

        self.user1 = self.account1.profile.user
        self.user2 = self.account2.profile.user

        self.now = timezone.now()
        self.d1 = self.now - timedelta(days=1)
        self.d2 = self.now - timedelta(days=2)

    def test_for_user(self):
        result1 = BankAccount.objects.for_user(self.user1).get()
        result2 = BankAccount.objects.for_user(self.user2).get()
        self.assertEqual(result1.pk, self.account1.pk)
        self.assertEqual(result2.pk, self.account2.pk)

    def test_balance_with_no_transactions(self):
        self.assertEqual(self.get_balance(self.account1), Decimal(0))
        self.assertEqual(self.get_balance(self.account2), Decimal(0))

    def test_balance_with_transactions(self):
        transaction1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
        )
        transaction2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
        )
        total = transaction1.amount + transaction2.amount
        self.assertEqual(self.get_balance(self.account1), -total)
        self.assertEqual(self.get_balance(self.account2), total)

    def test_balance_excludes_pending_transactions_by_default(self):
        baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_PENDING,
            origin=self.account1,
            destination=self.account2,
        )
        self.assertEqual(self.get_balance(self.account1), Decimal(0))
        self.assertEqual(self.get_balance(self.account2), Decimal(0))

    def test_balance_with_custom_statuses(self):
        transaction1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_PENDING,
            origin=self.account1,
            destination=self.account2,
        )
        transaction2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_PROCESSING,
            origin=self.account1,
            destination=self.account2,
        )
        total = transaction1.amount + transaction2.amount
        statuses = [BankTransactionStatus.PENDING, BankTransactionStatus.PROCESSING]
        self.assertEqual(self.get_balance(self.account1, statuses=statuses), -total)
        self.assertEqual(self.get_balance(self.account2, statuses=statuses), total)

    def test_balance_with_timestamp_filter(self):
        transaction1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
            timestamp=self.d2,
        )
        transaction2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
            timestamp=self.d1,
        )
        transaction3 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
            timestamp=self.now,
        )

        total_d2 = transaction1.amount
        total_d1 = transaction1.amount + transaction2.amount
        total_now = transaction1.amount + transaction2.amount + transaction3.amount
        self.assertEqual(self.get_balance(account=self.account1, timestamp=self.d2), -total_d2)
        self.assertEqual(self.get_balance(account=self.account1, timestamp=self.d1), -total_d1)
        self.assertEqual(self.get_balance(account=self.account1, timestamp=self.now), -total_now)
        self.assertEqual(self.get_balance(account=self.account2, timestamp=self.d2), total_d2)
        self.assertEqual(self.get_balance(account=self.account2, timestamp=self.d1), total_d1)
        self.assertEqual(self.get_balance(account=self.account2, timestamp=self.now), total_now)

    def test_balance_with_inflow(self):
        inflow1 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW, account=self.account1)
        inflow2 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW, account=self.account1)
        self.assertEqual(self.get_balance(self.account1), inflow1.amount + inflow2.amount)

    def test_balance_with_outflow(self):
        outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW, account=self.account1)
        self.assertEqual(self.get_balance(self.account1), -outflow.amount)

    def test_balance_with_inflow_outflow_and_transactions(self):
        inflow = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW, account=self.account1)
        outflow = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW, account=self.account1)
        incoming = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account2,
            destination=self.account1,
        )
        outgoing = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
        )

        expected = inflow.amount - outflow.amount + incoming.amount - outgoing.amount
        self.assertEqual(self.get_balance(self.account1), expected)

    def test_balance_inflow_outflow_with_timestamp_filter(self):
        inflow_d2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_INFLOW,
            account=self.account1,
            timestamp=self.d2,
        )
        inflow_d1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_INFLOW,
            account=self.account1,
            timestamp=self.d1,
        )

        outflow_d2 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_OUTFLOW,
            account=self.account1,
            timestamp=self.d2,
        )
        outflow_d1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_OUTFLOW,
            account=self.account1,
            timestamp=self.d1,
        )

        total_d2 = inflow_d2.amount - outflow_d2.amount
        total_d1 = inflow_d2.amount + inflow_d1.amount - outflow_d2.amount - outflow_d1.amount

        self.assertEqual(self.get_balance(self.account1, timestamp=self.d2), total_d2)
        self.assertEqual(self.get_balance(self.account1, timestamp=self.d1), total_d1)
        self.assertEqual(self.get_balance(self.account1, timestamp=self.now), total_d1)


class BankAccountTransactionQuerySetTest(TestCase):
    def test_for_user(self):
        profile = baker.make_recipe(Recipe.PROFILE)
        account1 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)
        account2 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=profile)

        transaction1 = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED, origin=account1, destination=account2
        )
        transaction2 = baker.make_recipe(Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED, origin=account1)
        transaction3 = baker.make_recipe(Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED)

        queryset = BankAccountTransaction.objects.for_user(profile.user)
        self.assertIn(transaction1, queryset)
        self.assertNotIn(transaction2, queryset)
        self.assertNotIn(transaction3, queryset)


class BankAccountInflowQuerySetTest(TestCase):
    def test_for_user(self):
        inflow1 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        inflow2 = baker.make_recipe(Recipe.BANK_ACCOUNT_INFLOW)
        user1 = inflow1.account.profile.user
        user2 = inflow2.account.profile.user

        self.assertIn(inflow1, BankAccountInflow.objects.for_user(user1))
        self.assertIn(inflow2, BankAccountInflow.objects.for_user(user2))
        self.assertNotIn(inflow1, BankAccountInflow.objects.for_user(user2))
        self.assertNotIn(inflow2, BankAccountInflow.objects.for_user(user1))


class BankAccountOutflowQuerySetTest(TestCase):
    def test_for_user(self):
        outflow1 = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        outflow2 = baker.make_recipe(Recipe.BANK_ACCOUNT_OUTFLOW)
        user1 = outflow1.account.profile.user
        user2 = outflow2.account.profile.user

        self.assertIn(outflow1, BankAccountOutflow.objects.for_user(user1))
        self.assertIn(outflow2, BankAccountOutflow.objects.for_user(user2))
        self.assertNotIn(outflow1, BankAccountOutflow.objects.for_user(user2))
        self.assertNotIn(outflow2, BankAccountOutflow.objects.for_user(user1))


class BTCSwapQuerySetTest(TestCase):
    def test_for_user(self):
        swap1 = baker.make_recipe(Recipe.BTC_SWAP)
        swap2 = baker.make_recipe(Recipe.BTC_SWAP)
        user1 = swap1.profile.user
        user2 = swap2.profile.user

        self.assertIn(swap1, BTCSwap.objects.for_user(user1))
        self.assertIn(swap2, BTCSwap.objects.for_user(user2))
        self.assertNotIn(swap1, BTCSwap.objects.for_user(user2))
        self.assertNotIn(swap2, BTCSwap.objects.for_user(user1))


class BankAccountQuerySetActivityTest(TestCase):
    def setUp(self):
        self.profile = baker.make_recipe(Recipe.PROFILE)
        self.user = self.profile.user
        self.account1 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.account2 = baker.make_recipe(Recipe.BANK_ACCOUNT, profile=self.profile)
        self.other_account = baker.make_recipe(Recipe.BANK_ACCOUNT)

        self.now = timezone.now()
        self.d1 = self.now - timedelta(days=1)
        self.d2 = self.now - timedelta(days=2)

        self.inflow = baker.make_recipe(
            Recipe.BANK_ACCOUNT_INFLOW,
            account=self.account1,
            amount=Decimal("100.00"),
            description="inflow-1",
            timestamp=self.d2,
        )
        self.outflow = baker.make_recipe(
            Recipe.BANK_ACCOUNT_OUTFLOW,
            account=self.account2,
            amount=Decimal("40.00"),
            description="outflow-2",
            timestamp=self.d1,
        )
        self.transaction = baker.make_recipe(
            Recipe.BANK_ACCOUNT_TRANSACTION_COMPLETED,
            origin=self.account1,
            destination=self.account2,
            amount=Decimal("25.00"),
            description="transfer-1-2",
            timestamp=self.now,
        )
        self.other_inflow = baker.make_recipe(
            Recipe.BANK_ACCOUNT_INFLOW,
            account=self.other_account,
            amount=Decimal("999.00"),
            description="other-user",
            timestamp=self.now,
        )

    def activity_rows(self, user, accounts=None):
        return list(BankAccount.objects.activity(user, accounts=accounts))

    def test_returns_user_activity_without_accounts_filter(self):
        rows = self.activity_rows(self.user)
        self.assertEqual(len(rows), 3)
        by_kind = {row["kind"]: row for row in rows}
        self.assertEqual(by_kind["inflow"]["amount"], self.inflow.amount)
        self.assertEqual(by_kind["inflow"]["description"], self.inflow.description)
        self.assertEqual(by_kind["outflow"]["amount"], self.outflow.amount)
        self.assertEqual(by_kind["transaction"]["amount"], self.transaction.amount)
        self.assertNotIn(self.other_inflow.description, [row["description"] for row in rows])

    def test_excludes_other_users_activity(self):
        rows = self.activity_rows(self.other_account.profile.user)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["description"], self.other_inflow.description)
        self.assertEqual(rows[0]["kind"], "inflow")

    def test_filter_by_single_account(self):
        rows = self.activity_rows(self.user, accounts=[self.account1])
        kinds = {row["kind"] for row in rows}
        descriptions = {row["description"] for row in rows}
        self.assertEqual(kinds, {"inflow", "transaction"})
        self.assertIn(self.inflow.description, descriptions)
        self.assertIn(self.transaction.description, descriptions)
        self.assertNotIn(self.outflow.description, descriptions)

    def test_filter_by_multiple_accounts(self):
        rows = self.activity_rows(self.user, accounts=[self.account1, self.account2])
        self.assertEqual(len(rows), 3)
        descriptions = {row["description"] for row in rows}
        self.assertEqual(
            descriptions,
            {
                self.inflow.description,
                self.outflow.description,
                self.transaction.description,
            },
        )

    def test_empty_accounts_list_returns_no_rows(self):
        rows = self.activity_rows(self.user, accounts=[])
        self.assertEqual(rows, [])

    def test_foreign_account_in_list_is_ignored(self):
        rows = self.activity_rows(self.user, accounts=[self.other_account])
        self.assertEqual(rows, [])

    def test_ordered_by_timestamp_descending(self):
        rows = self.activity_rows(self.user)
        timestamps = [row["timestamp"] for row in rows]
        self.assertEqual(timestamps, sorted(timestamps, reverse=True))
        self.assertEqual(rows[0]["kind"], "transaction")
        self.assertEqual(rows[1]["kind"], "outflow")
        self.assertEqual(rows[2]["kind"], "inflow")
