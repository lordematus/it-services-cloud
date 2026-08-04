import faker
from accounts.models import User
from model_bakery.recipe import Recipe, foreign_key

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BankTransactionStatus,
    BTCSwap,
    FinTrackProfile,
)

fake = faker.Faker()

user_no_profile = Recipe(User)

profile = Recipe(FinTrackProfile)
bank_account = Recipe(BankAccount, profile=foreign_key(profile))
bank_account_transaction = Recipe(
    BankAccountTransaction,
    origin=foreign_key(bank_account),
    destination=foreign_key(bank_account),
    amount=fake.random_int,
)
bank_account_transaction_completed = bank_account_transaction.extend(
    status=BankTransactionStatus.COMPLETED
)
bank_account_transaction_pending = bank_account_transaction.extend(
    status=BankTransactionStatus.PENDING
)
bank_account_transaction_processing = bank_account_transaction.extend(
    status=BankTransactionStatus.PROCESSING
)
bank_account_inflow = Recipe(BankAccountInflow, account=foreign_key(bank_account))
bank_account_outflow = Recipe(BankAccountOutflow, account=foreign_key(bank_account))
btc_swap = Recipe(
    BTCSwap,
    profile=foreign_key(profile),
    eur=fake.pydecimal(left_digits=4, right_digits=2, positive=True),
    eur_usd_fee=fake.pydecimal(left_digits=2, right_digits=2, positive=True),
    usd=fake.pydecimal(left_digits=4, right_digits=2, positive=True),
    usd_btc_fee=fake.pydecimal(left_digits=2, right_digits=2, positive=True),
    btc=fake.pydecimal(left_digits=2, right_digits=8, positive=True),
    transaction_hash=fake.sha256,
    order_id=fake.uuid4,
)
