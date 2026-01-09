from rest_framework import serializers
from .models import Task, User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'role', 'email']
        ref_name = 'sdkfbgjbdfjgjdf'


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'price', 'state', 'created_by', 'assigned_to', 'deadline_at', 'created_at', 'updated_at']
        read_only_fields = ['created_by', 'created_at', 'updated_at']
        ref_name = 'sdkfbgjbdfjgjdfddd'
