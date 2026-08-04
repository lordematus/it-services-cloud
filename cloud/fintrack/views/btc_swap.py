from django.db.models import TextChoices
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from fintrack.forms import BTCSwapForm
from fintrack.models import BTCSwap
from fintrack.views import FinTrackProfileMixin, UserFormKwargsMixin


class TemplateName(TextChoices):
    BTC_SWAP_LIST = "fintrack/btc_swap_list.html"
    BTC_SWAP_FORM = "fintrack/btc_swap_form.html"
    BTC_SWAP_DELETE = "fintrack/btc_swap_confirm_delete.html"


class URLName(TextChoices):
    BTC_SWAP_LIST = "fintrack:btc-swap-list"
    BTC_SWAP_CREATE = "fintrack:btc-swap-create"
    BTC_SWAP_UPDATE = "fintrack:btc-swap-update"
    BTC_SWAP_DELETE = "fintrack:btc-swap-delete"


class ContextObjectName(TextChoices):
    BTC_SWAP_LIST = "btc_swaps"
    BTC_SWAP_DETAIL = "btc_swap"


class BTCSwapListView(FinTrackProfileMixin, ListView):
    template_name = TemplateName.BTC_SWAP_LIST
    context_object_name = ContextObjectName.BTC_SWAP_LIST

    def get_queryset(self):
        return BTCSwap.objects.for_user(self.request.user)


class BTCSwapCreateView(UserFormKwargsMixin, FinTrackProfileMixin, CreateView):
    form_class = BTCSwapForm
    template_name = TemplateName.BTC_SWAP_FORM
    success_url = reverse_lazy(URLName.BTC_SWAP_LIST)
    context_object_name = ContextObjectName.BTC_SWAP_DETAIL

    def get_queryset(self):
        return BTCSwap.objects.for_user(self.request.user)


class BTCSwapUpdateView(UserFormKwargsMixin, FinTrackProfileMixin, UpdateView):
    form_class = BTCSwapForm
    template_name = TemplateName.BTC_SWAP_FORM
    success_url = reverse_lazy(URLName.BTC_SWAP_LIST)
    context_object_name = ContextObjectName.BTC_SWAP_DETAIL

    def get_queryset(self):
        return BTCSwap.objects.for_user(self.request.user)


class BTCSwapDeleteView(FinTrackProfileMixin, DeleteView):
    template_name = TemplateName.BTC_SWAP_DELETE
    success_url = reverse_lazy(URLName.BTC_SWAP_LIST)
    context_object_name = ContextObjectName.BTC_SWAP_DETAIL

    def get_queryset(self):
        return BTCSwap.objects.for_user(self.request.user)
