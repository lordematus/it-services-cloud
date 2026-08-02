from django import forms

from fintrack.models import BankAccount


class BankAccountCreateForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["name"]

    def save(self, user, commit=False):
        self.instance.profile = user.fintrack_profile
        return super().save(commit=commit)
