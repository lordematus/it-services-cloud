from model_bakery.recipe import Recipe, foreign_key

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    FinTrackProfile,
)

profile = Recipe(FinTrackProfile)
bank_account = Recipe(BankAccount, profile=foreign_key(profile))
bank_transaction = Recipe(
    BankAccountTransaction,
    origin=foreign_key(bank_account),
    destination=foreign_key(bank_account),
)
inflow = Recipe(BankAccountInflow, account=foreign_key(bank_account))
outflow = Recipe(BankAccountOutflow, account=foreign_key(bank_account))
