from django.urls import include, path

from fintrack.views.bank_account import (
    BankAccountCreateView,
    BankAccountDeleteView,
    BankAccountListView,
    BankAccountUpdateView,
)

app_name = "fintrack"

urlpatterns = [
    path(
        "bank-account/",
        include(
            [
                path("list/", BankAccountListView.as_view(), name="bank-account-list"),
                path(
                    "create/",
                    BankAccountCreateView.as_view(),
                    name="bank-account-create",
                ),
                path(
                    "<int:pk>/update/",
                    BankAccountUpdateView.as_view(),
                    name="bank-account-update",
                ),
                path(
                    "<int:pk>/delete/",
                    BankAccountDeleteView.as_view(),
                    name="bank-account-delete",
                ),
            ]
        ),
    ),
]
