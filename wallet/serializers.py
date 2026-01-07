from rest_framework import serializers
from .models import Withdrawal
from .models import WalletHistory

class WithdrawRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)

# wallet/serializers.py
from rest_framework import serializers


class WithdrawSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=1,
    )



class WithdrawalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Withdrawal
        fields = "__all__"

class WalletHistorySerializer(serializers.ModelSerializer):
    reference_task_id = serializers.UUIDField(allow_null=True, required=False)
    reference_withdrawal_id = serializers.UUIDField(allow_null=True, required=False)
    meta = serializers.JSONField(required=False)

    class Meta:
        model = WalletHistory
        fields = [
            'id',
            'type',
            'amount',
            'created_at',
            'reference_task_id',
            'reference_withdrawal_id',
            'meta',
        ]

    def validate(self, attrs):
        if attrs.get('type') == 'admin_correction' and not attrs.get('meta', {}).get('comment'):
            raise serializers.ValidationError("Meta.comment is required for admin_correction")
        return attrs