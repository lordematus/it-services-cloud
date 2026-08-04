from django import forms

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BTCSwap,
)


class BankAccountCreateForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["name"]

    def save(self, user, commit=True):
        self.instance.profile = user.fintrack_profile
        return super().save(commit=commit)


class BankAccountUpdateForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["name"]


class BankAccountInflowForm(forms.ModelForm):
    class Meta:
        model = BankAccountInflow
        fields = ["account", "amount", "description", "timestamp"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["account"].queryset = BankAccount.objects.for_user(user)


class BankAccountOutflowForm(forms.ModelForm):
    class Meta:
        model = BankAccountOutflow
        fields = ["account", "amount", "description", "timestamp"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["account"].queryset = BankAccount.objects.for_user(user)


class BankAccountTransactionForm(forms.ModelForm):
    class Meta:
        model = BankAccountTransaction
        fields = ["origin", "destination", "status", "amount", "description", "timestamp"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        accounts = BankAccount.objects.for_user(user)
        self.fields["origin"].queryset = accounts
        self.fields["destination"].queryset = accounts


class BTCSwapForm(forms.ModelForm):
    class Meta:
        model = BTCSwap
        fields = [
            "timestamp",
            "eur",
            "eur_usd_fee",
            "usd",
            "usd_btc_fee",
            "btc",
            "transaction_hash",
            "order_id",
        ]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def save(self, commit=True):
        self.instance.profile = self.user.fintrack_profile
        return super().save(commit=commit)
