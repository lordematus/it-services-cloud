from django.contrib import admin

from fintrack.models import (
    BankAccount,
    BankAccountInflow,
    BankAccountOutflow,
    BankAccountTransaction,
    BTCSwap,
    FinTrackProfile,
)


@admin.register(FinTrackProfile)
class FinTrackProfileAdmin(admin.ModelAdmin):
    list_display = ("user",)
    search_fields = ("user__username", "user__email")


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "profile", "name")
    search_fields = ("profile__user__username", "profile__user__email", "name")


@admin.register(BankAccountInflow)
class BankAccountInflowAdmin(admin.ModelAdmin):
    list_display = ("id", "account", "amount", "description", "timestamp")
    list_filter = ("timestamp",)
    search_fields = (
        "account__profile__user__username",
        "account__profile__user__email",
        "description",
    )


@admin.register(BankAccountOutflow)
class BankAccountOutflowAdmin(admin.ModelAdmin):
    list_display = ("id", "account", "amount", "description", "timestamp")
    list_filter = ("timestamp",)
    search_fields = (
        "account__profile__user__username",
        "account__profile__user__email",
        "description",
    )


@admin.register(BankAccountTransaction)
class BankAccountTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "origin",
        "destination",
        "status",
        "timestamp",
        "amount",
        "description",
    )
    list_filter = ("status", "timestamp")
    search_fields = (
        "origin__profile__user__username",
        "origin__profile__user__email",
        "destination__profile__user__username",
        "destination__profile__user__email",
        "description",
    )


@admin.register(BTCSwap)
class BTCSwapAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "profile",
        "timestamp",
        "eur",
        "eur_usd_fee",
        "usd",
        "usd_btc_fee",
        "btc",
        "transaction_hash",
        "order_id",
    )
    list_filter = ("timestamp",)
    search_fields = (
        "profile__user__username",
        "profile__user__email",
        "transaction_hash",
        "order_id",
    )
