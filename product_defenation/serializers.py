from rest_framework import serializers
from .models import Ledger, Withdraw, TaskHold

class LedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = '__all__'
        ref_name = 'typesss'

class LedgerEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = '__all__'
        ref_name = 'typeghfghsss'

from rest_framework import serializers
from .models import Withdraw
from django.contrib.auth import get_user_model

User = get_user_model()

class WithdrawSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    normalized_body = serializers.JSONField()

    class Meta:
        model = Withdraw
        fields = '__all__'
        read_only_fields = ['status', 'ledger_entry']

    def validate(self, data):
        if not data.get('normalized_body'):
            raise serializers.ValidationError({"normalized_body": "This field is required."})
        return data



class TaskHoldSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskHold
        fields = '__all__'
        ref_name = 'typageytgfesss'
