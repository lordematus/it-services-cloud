from django.conf import settings
from django.db import models
from django.db.models import CharField, DecimalField, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone


class BankTransactionStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    COMPLETED = "completed", "Completed"


class FinTrackProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="fintrack_profile",
    )


class BankAccountQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(profile__user=user)

    def with_balance(self, timestamp=None, statuses=None):
        statuses = statuses or [
            BankTransactionStatus.PROCESSING,
            BankTransactionStatus.COMPLETED,
        ]
        incoming_qs = BankAccountTransaction.objects.filter(
            destination=OuterRef("pk"), status__in=statuses
        )
        outgoing_qs = BankAccountTransaction.objects.filter(
            origin=OuterRef("pk"), status__in=statuses
        )
        inflow_qs = BankAccountInflow.objects.filter(account=OuterRef("pk"))
        outflow_qs = BankAccountOutflow.objects.filter(account=OuterRef("pk"))

        if timestamp is not None:
            incoming_qs = incoming_qs.filter(timestamp__lte=timestamp)
            outgoing_qs = outgoing_qs.filter(timestamp__lte=timestamp)
            inflow_qs = inflow_qs.filter(timestamp__lte=timestamp)
            outflow_qs = outflow_qs.filter(timestamp__lte=timestamp)

        def subquery_sum(qs, group_field):
            return Coalesce(
                Subquery(
                    qs.values(group_field).annotate(total=Sum("amount")).values("total"),
                    output_field=DecimalField(),
                ),
                Value(0),
                output_field=DecimalField(),
            )

        return self.annotate(
            balance=(
                subquery_sum(incoming_qs, "destination")
                + subquery_sum(inflow_qs, "account")
                - subquery_sum(outgoing_qs, "origin")
                - subquery_sum(outflow_qs, "account")
            )
        )

    def activity(self, user, accounts=None):
        inflows = BankAccountInflow.objects.for_user(user)
        outflows = BankAccountOutflow.objects.for_user(user)
        transactions = BankAccountTransaction.objects.for_user(user)

        if accounts is not None:
            account_ids = [getattr(account, "pk", account) for account in accounts]
            account_ids = list(
                BankAccount.objects.for_user(user)
                .filter(pk__in=account_ids)
                .values_list("pk", flat=True)
            )
            inflows = inflows.filter(account_id__in=account_ids)
            outflows = outflows.filter(account_id__in=account_ids)
            transactions = transactions.filter(
                Q(origin_id__in=account_ids) | Q(destination_id__in=account_ids)
            )

        fields = ("amount", "description", "timestamp", "kind")
        inflow_qs = inflows.annotate(kind=Value("inflow", output_field=CharField())).values(*fields)
        outflow_qs = outflows.annotate(kind=Value("outflow", output_field=CharField())).values(
            *fields
        )
        transaction_qs = transactions.annotate(
            kind=Value("transaction", output_field=CharField())
        ).values(*fields)

        return inflow_qs.union(outflow_qs, transaction_qs).order_by("-timestamp")


class BankAccount(models.Model):
    profile = models.ForeignKey(
        FinTrackProfile, on_delete=models.CASCADE, related_name="bank_accounts"
    )
    name = models.CharField(max_length=255)

    objects = BankAccountQuerySet.as_manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["profile", "name"],
                name="%(app_label)s_%(class)s_unique_profile_name",
            )
        ]

    def __str__(self):
        return self.name


class BankAccountTransactionQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(origin__profile__user=user, destination__profile__user=user)


class BankAccountTransaction(models.Model):
    origin = models.ForeignKey(
        BankAccount, on_delete=models.CASCADE, related_name="outgoing_transactions"
    )
    destination = models.ForeignKey(
        BankAccount, on_delete=models.CASCADE, related_name="incoming_transactions"
    )
    status = models.CharField(
        max_length=20,
        choices=BankTransactionStatus.choices,
        default=BankTransactionStatus.PENDING,
    )
    timestamp = models.DateTimeField(default=timezone.now)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255, default="")

    objects = BankAccountTransactionQuerySet.as_manager()


class BankAccountInflowQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(account__profile__user=user)


class BankAccountInflow(models.Model):
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="inflows")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255, default="")
    timestamp = models.DateTimeField(default=timezone.now)

    objects = BankAccountInflowQuerySet.as_manager()


class BankAccountOutflowQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(account__profile__user=user)


class BankAccountOutflow(models.Model):
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="outflows")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255, default="")
    timestamp = models.DateTimeField(default=timezone.now)

    objects = BankAccountOutflowQuerySet.as_manager()


class BTCSwapQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(profile__user=user)


class BTCSwap(models.Model):
    profile = models.ForeignKey(FinTrackProfile, on_delete=models.CASCADE, related_name="btc_swaps")
    timestamp = models.DateTimeField(default=timezone.now)
    eur = models.DecimalField(max_digits=12, decimal_places=2)
    eur_usd_fee = models.DecimalField(max_digits=12, decimal_places=2)
    usd = models.DecimalField(max_digits=12, decimal_places=2)
    usd_btc_fee = models.DecimalField(max_digits=12, decimal_places=2)
    btc = models.DecimalField(max_digits=16, decimal_places=8)
    transaction_hash = models.CharField(max_length=64)
    order_id = models.CharField(max_length=64)

    objects = BTCSwapQuerySet.as_manager()
