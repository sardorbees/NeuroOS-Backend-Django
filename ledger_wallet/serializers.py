from rest_framework import serializers
from .models import LedgerEntry, Wallet

class LedgerEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = LedgerEntry
        fields = ['id', 'user', 'type', 'amount', 'note', 'created_at']

    def create(self, validated_data):
        entry = LedgerEntry.objects.create(**validated_data)
        # пересчет баланса после каждой записи (кроме withdraw_paid)
        if entry.type != 'withdraw_paid':
            entry.user.wallet.recalc_balance()
        return entry

class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ['user', 'balance']
