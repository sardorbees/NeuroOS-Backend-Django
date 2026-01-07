# views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import User, Task, Withdrawal, Ledger
from .serializers import UserSerializer, TaskSerializer, WithdrawalSerializer, LedgerSerializer
from django.utils import timezone

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer


class WithdrawalViewSet(viewsets.ModelViewSet):
    queryset = Withdrawal.objects.all()
    serializer_class = WithdrawalSerializer

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        withdrawal = self.get_object()
        if withdrawal.status != 'requested':
            return Response({"detail": "Withdrawal must be in requested state."}, status=status.HTTP_400_BAD_REQUEST)
        withdrawal.status = 'approved'
        withdrawal.reviewed_by = request.user if hasattr(request, 'user') else None
        withdrawal.reviewed_at = timezone.now()
        withdrawal.save()
        return Response({"status": "approved"})


    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        withdrawal = self.get_object()
        if withdrawal.status not in ['requested', 'approved']:
            return Response({"detail": "Cannot reject withdrawal in this state."}, status=status.HTTP_400_BAD_REQUEST)
        withdrawal.status = 'rejected'
        withdrawal.rejected_at = timezone.now()
        withdrawal.reviewed_by = request.user if hasattr(request, 'user') else None
        withdrawal.reviewed_at = timezone.now()
        withdrawal.save()
        return Response({"status": "rejected"})


class LedgerViewSet(viewsets.ModelViewSet):
    queryset = Ledger.objects.all()
    serializer_class = LedgerSerializer
