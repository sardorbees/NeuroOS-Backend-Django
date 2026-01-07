from rest_framework import serializers
from .models import Balance, Ledger


class BalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Balance
        fields = ("amount", "updated_at")


class LedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = "__all__"


from rest_framework import serializers
from decimal import Decimal


class MoneyOperationSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
