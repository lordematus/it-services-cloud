from decimal import Decimal

from django.db.models import TextChoices
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from fintrack.forms import (
    BankAccountCreateForm,
    BankAccountInflowForm,
    BankAccountOutflowForm,
    BankAccountTransactionForm,
    BankAccountUpdateForm,
)
from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
)
from fintrack.views import FinTrackProfileMixin, UserFormKwargsMixin


class TemplateName(TextChoices):
    BANK_ACCOUNT_LIST = "fintrack/bank_account_list.html"
    BANK_ACCOUNT_DETAIL = "fintrack/bank_account_detail.html"
    BANK_ACCOUNT_FORM = "fintrack/bank_account_form.html"
    BANK_ACCOUNT_DELETE = "fintrack/bank_account_confirm_delete.html"
    BANK_ACCOUNT_INFLOW_LIST = "fintrack/bank_account_inflow_list.html"
    BANK_ACCOUNT_INFLOW_FORM = "fintrack/bank_account_inflow_form.html"
    BANK_ACCOUNT_INFLOW_DELETE = "fintrack/bank_account_inflow_confirm_delete.html"
    BANK_ACCOUNT_OUTFLOW_LIST = "fintrack/bank_account_outflow_list.html"
    BANK_ACCOUNT_OUTFLOW_FORM = "fintrack/bank_account_outflow_form.html"
    BANK_ACCOUNT_OUTFLOW_DELETE = "fintrack/bank_account_outflow_confirm_delete.html"
    BANK_ACCOUNT_TRANSACTION_LIST = "fintrack/bank_account_transaction_list.html"
    BANK_ACCOUNT_TRANSACTION_FORM = "fintrack/bank_account_transaction_form.html"
    BANK_ACCOUNT_TRANSACTION_DELETE = "fintrack/bank_account_transaction_confirm_delete.html"


class URLName(TextChoices):
    BANK_ACCOUNT_LIST = "fintrack:bank-account-list"
    BANK_ACCOUNT_CREATE = "fintrack:bank-account-create"
    BANK_ACCOUNT_DETAIL = "fintrack:bank-account-detail"
    BANK_ACCOUNT_UPDATE = "fintrack:bank-account-update"
    BANK_ACCOUNT_DELETE = "fintrack:bank-account-delete"
    BANK_ACCOUNT_INFLOW_LIST = "fintrack:bank-account-inflow-list"
    BANK_ACCOUNT_INFLOW_CREATE = "fintrack:bank-account-inflow-create"
    BANK_ACCOUNT_INFLOW_UPDATE = "fintrack:bank-account-inflow-update"
    BANK_ACCOUNT_INFLOW_DELETE = "fintrack:bank-account-inflow-delete"
    BANK_ACCOUNT_OUTFLOW_LIST = "fintrack:bank-account-outflow-list"
    BANK_ACCOUNT_OUTFLOW_CREATE = "fintrack:bank-account-outflow-create"
    BANK_ACCOUNT_OUTFLOW_UPDATE = "fintrack:bank-account-outflow-update"
    BANK_ACCOUNT_OUTFLOW_DELETE = "fintrack:bank-account-outflow-delete"
    BANK_ACCOUNT_TRANSACTION_LIST = "fintrack:bank-account-transaction-list"
    BANK_ACCOUNT_TRANSACTION_CREATE = "fintrack:bank-account-transaction-create"
    BANK_ACCOUNT_TRANSACTION_UPDATE = "fintrack:bank-account-transaction-update"
    BANK_ACCOUNT_TRANSACTION_DELETE = "fintrack:bank-account-transaction-delete"


class ContextObjectName(TextChoices):
    BANK_ACCOUNT_LIST = "bank_accounts"
    BANK_ACCOUNT_DETAIL = "bank_account"
    BANK_ACCOUNT_INFLOW_LIST = "bank_account_inflows"
    BANK_ACCOUNT_INFLOW_DETAIL = "bank_account_inflow"
    BANK_ACCOUNT_OUTFLOW_LIST = "bank_account_outflows"
    BANK_ACCOUNT_OUTFLOW_DETAIL = "bank_account_outflow"
    BANK_ACCOUNT_TRANSACTION_LIST = "bank_account_transactions"
    BANK_ACCOUNT_TRANSACTION_DETAIL = "bank_account_transaction"


class BankAccountListView(FinTrackProfileMixin, ListView):
    template_name = TemplateName.BANK_ACCOUNT_LIST
    context_object_name = ContextObjectName.BANK_ACCOUNT_LIST

    def get_queryset(self):
        return BankAccount.objects.for_user(self.request.user).with_balance()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_balance"] = sum(
            (account.balance for account in context[ContextObjectName.BANK_ACCOUNT_LIST]),
            start=Decimal(0),
        )
        return context


class BankAccountDetailView(FinTrackProfileMixin, DetailView):
    template_name = TemplateName.BANK_ACCOUNT_DETAIL
    context_object_name = ContextObjectName.BANK_ACCOUNT_DETAIL

    def get_queryset(self):
        return BankAccount.objects.for_user(self.request.user).with_balance()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["activity"] = BankAccount.objects.activity(
            self.request.user,
            accounts=[self.object],
        )
        return context


class BankAccountCreateView(FinTrackProfileMixin, CreateView):
    form_class = BankAccountCreateForm
    template_name = TemplateName.BANK_ACCOUNT_FORM
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)
    context_object_name = ContextObjectName.BANK_ACCOUNT_DETAIL

    def get_queryset(self):
        return BankAccount.objects.for_user(self.request.user)

    def form_valid(self, form):
        self.object = form.save(user=self.request.user)
        return HttpResponseRedirect(self.get_success_url())


class BankAccountUpdateView(FinTrackProfileMixin, UpdateView):
    form_class = BankAccountUpdateForm
    template_name = TemplateName.BANK_ACCOUNT_FORM
    context_object_name = ContextObjectName.BANK_ACCOUNT_DETAIL

    def get_queryset(self):
        return BankAccount.objects.for_user(self.request.user)

    def get_success_url(self):
        return reverse_lazy(URLName.BANK_ACCOUNT_DETAIL, kwargs={"pk": self.object.pk})


class BankAccountDeleteView(FinTrackProfileMixin, DeleteView):
    template_name = TemplateName.BANK_ACCOUNT_DELETE
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_LIST)
    context_object_name = ContextObjectName.BANK_ACCOUNT_DETAIL

    def get_queryset(self):
        return BankAccount.objects.for_user(self.request.user)


class BankAccountInflowListView(FinTrackProfileMixin, ListView):
    template_name = TemplateName.BANK_ACCOUNT_INFLOW_LIST
    context_object_name = ContextObjectName.BANK_ACCOUNT_INFLOW_LIST

    def get_queryset(self):
        return BankAccountInflow.objects.for_user(self.request.user)


class BankAccountInflowCreateView(UserFormKwargsMixin, FinTrackProfileMixin, CreateView):
    form_class = BankAccountInflowForm
    template_name = TemplateName.BANK_ACCOUNT_INFLOW_FORM
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST)
    context_object_name = ContextObjectName.BANK_ACCOUNT_INFLOW_DETAIL

    def get_queryset(self):
        return BankAccountInflow.objects.for_user(self.request.user)


class BankAccountInflowUpdateView(UserFormKwargsMixin, FinTrackProfileMixin, UpdateView):
    form_class = BankAccountInflowForm
    template_name = TemplateName.BANK_ACCOUNT_INFLOW_FORM
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST)
    context_object_name = ContextObjectName.BANK_ACCOUNT_INFLOW_DETAIL

    def get_queryset(self):
        return BankAccountInflow.objects.for_user(self.request.user)


class BankAccountInflowDeleteView(FinTrackProfileMixin, DeleteView):
    template_name = TemplateName.BANK_ACCOUNT_INFLOW_DELETE
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_INFLOW_LIST)
    context_object_name = ContextObjectName.BANK_ACCOUNT_INFLOW_DETAIL

    def get_queryset(self):
        return BankAccountInflow.objects.for_user(self.request.user)


class BankAccountOutflowListView(FinTrackProfileMixin, ListView):
    template_name = TemplateName.BANK_ACCOUNT_OUTFLOW_LIST
    context_object_name = ContextObjectName.BANK_ACCOUNT_OUTFLOW_LIST

    def get_queryset(self):
        return BankAccountOutflow.objects.for_user(self.request.user)


class BankAccountOutflowCreateView(UserFormKwargsMixin, FinTrackProfileMixin, CreateView):
    form_class = BankAccountOutflowForm
    template_name = TemplateName.BANK_ACCOUNT_OUTFLOW_FORM
    context_object_name = ContextObjectName.BANK_ACCOUNT_OUTFLOW_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST)

    def get_queryset(self):
        return BankAccountOutflow.objects.for_user(self.request.user)


class BankAccountOutflowUpdateView(UserFormKwargsMixin, FinTrackProfileMixin, UpdateView):
    form_class = BankAccountOutflowForm
    template_name = TemplateName.BANK_ACCOUNT_OUTFLOW_FORM
    context_object_name = ContextObjectName.BANK_ACCOUNT_OUTFLOW_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST)

    def get_queryset(self):
        return BankAccountOutflow.objects.for_user(self.request.user)


class BankAccountOutflowDeleteView(FinTrackProfileMixin, DeleteView):
    template_name = TemplateName.BANK_ACCOUNT_OUTFLOW_DELETE
    context_object_name = ContextObjectName.BANK_ACCOUNT_OUTFLOW_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_OUTFLOW_LIST)

    def get_queryset(self):
        return BankAccountOutflow.objects.for_user(self.request.user)


class BankAccountTransactionListView(FinTrackProfileMixin, ListView):
    template_name = TemplateName.BANK_ACCOUNT_TRANSACTION_LIST
    context_object_name = ContextObjectName.BANK_ACCOUNT_TRANSACTION_LIST

    def get_queryset(self):
        return BankAccountTransaction.objects.for_user(self.request.user)


class BankAccountTransactionCreateView(UserFormKwargsMixin, FinTrackProfileMixin, CreateView):
    form_class = BankAccountTransactionForm
    template_name = TemplateName.BANK_ACCOUNT_TRANSACTION_FORM
    context_object_name = ContextObjectName.BANK_ACCOUNT_TRANSACTION_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST)

    def get_queryset(self):
        return BankAccountTransaction.objects.for_user(self.request.user)


class BankAccountTransactionUpdateView(UserFormKwargsMixin, FinTrackProfileMixin, UpdateView):
    form_class = BankAccountTransactionForm
    template_name = TemplateName.BANK_ACCOUNT_TRANSACTION_FORM
    context_object_name = ContextObjectName.BANK_ACCOUNT_TRANSACTION_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST)

    def get_queryset(self):
        return BankAccountTransaction.objects.for_user(self.request.user)


class BankAccountTransactionDeleteView(FinTrackProfileMixin, DeleteView):
    template_name = TemplateName.BANK_ACCOUNT_TRANSACTION_DELETE
    context_object_name = ContextObjectName.BANK_ACCOUNT_TRANSACTION_DETAIL
    success_url = reverse_lazy(URLName.BANK_ACCOUNT_TRANSACTION_LIST)

    def get_queryset(self):
        return BankAccountTransaction.objects.for_user(self.request.user)
