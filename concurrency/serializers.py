from rest_framework import serializers
from .models import Ledger, Task, User

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title']

class LedgerSerializer(serializers.ModelSerializer):
    task = TaskSerializer(source='reference_task', read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Ledger
        fields = ['id', 'user', 'task', 'type', 'amount', 'created_at']

class TaskHoldSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)

