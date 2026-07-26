from django.db.models import TextChoices
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from fintrack.models import (
    BankAccount,
)


class TemplateName(TextChoices):
    BANK_ACCOUNT_LIST = "fintrack/bank_account_list.html"
    BANK_ACCOUNT_FORM = "fintrack/bank_account_form.html"
    BANK_ACCOUNT_DELETE = "fintrack/bank_account_confirm_delete.html"


class URLName(TextChoices):
    BANK_ACCOUNT_LIST = "fintrack:bank-account-list"
    BANK_ACCOUNT_CREATE = "fintrack:bank-account-create"
    BANK_ACCOUNT_UPDATE = "fintrack:bank-account-update"
    BANK_ACCOUNT_DELETE = "fintrack:bank-account-delete"


class BankAccountListView(ListView):
    model = BankAccount
    template_name = TemplateName.BANK_ACCOUNT_LIST
    context_object_name = "bank_accounts"

    def get_queryset(self):
        return BankAccount.objects.filter(
            profile=self.request.user.fintrack_profile
        ).balance()


class BankAccountCreateView(CreateView):
    model = BankAccount
    template_name = TemplateName.BANK_ACCOUNT_FORM
    fields = ["profile", "name"]
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)

    def get_queryset(self):
        return BankAccount.objects.filter(profile=self.request.user.fintrack_profile)

    def get_initial(self):
        initial = super().get_initial()
        initial["profile"] = self.request.user.fintrack_profile
        return initial


class BankAccountUpdateView(UpdateView):
    model = BankAccount
    template_name = TemplateName.BANK_ACCOUNT_FORM
    fields = ["name"]
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)

    def get_queryset(self):
        return BankAccount.objects.filter(profile=self.request.user.fintrack_profile)


class BankAccountDeleteView(DeleteView):
    model = BankAccount
    template_name = TemplateName.BANK_ACCOUNT_DELETE
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)

    def get_queryset(self):
        return BankAccount.objects.filter(profile=self.request.user.fintrack_profile)
