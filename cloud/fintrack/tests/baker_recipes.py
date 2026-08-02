import faker
from accounts.models import User
from model_bakery.recipe import Recipe, foreign_key

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BankTransactionStatus,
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
