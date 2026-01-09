from rest_framework import serializers
from .models import Wallet, Withdrawal, Ledger

class LedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = ['id', 'amount', 'type', 'reference_task_id', 'reference_withdrawal_id', 'created_at', 'meta']

class WithdrawalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Withdrawal
        fields = [
            'id', 'amount', 'status', 'requested_at', 'reviewed_at', 
            'paid_at', 'rejected_at', 'reviewed_by', 'meta'
        ]

class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ['balance_available', 'balance_pending']