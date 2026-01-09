# serializers.py
from rest_framework import serializers
from .models import User, Task, Withdrawal, Ledger
from django.db.models import Q

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
        ref_name = 'DataModelUser'


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
        ref_name = 'DataModelTask'


class WithdrawalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Withdrawal
        fields = '__all__'
        ref_name = 'DataModelWithdrawal'

    def validate(self, data):
        user = data.get('user') or self.instance.user
        status = data.get('status') or self.instance.status if self.instance else data['status']

        # Проверка на один активный вывод
        if status in ['requested', 'approved']:
            exists = Withdrawal.objects.filter(
                user=user,
                status__in=['requested', 'approved']
            )
            if self.instance:
                exists = exists.exclude(pk=self.instance.pk)
            if exists.exists():
                raise serializers.ValidationError("User already has an active withdrawal.")
        return data


class LedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = '__all__'
        ref_name = 'DataModelLedger'
