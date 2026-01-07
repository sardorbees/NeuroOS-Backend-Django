# audit/views.py
from rest_framework import generics, permissions
from .models import AuditLog
from .serializers import AuditLogSerializer

class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAdminUser]  # Только админы
    queryset = AuditLog.objects.all().order_by('-created_at')
    pagination_class = None  # можно добавить PageNumberPagination, если нужно
