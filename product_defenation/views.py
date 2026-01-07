from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Withdraw, Ledger
from .serializers import WithdrawSerializer, LedgerEntrySerializer
from django.shortcuts import get_object_or_404

class WithdrawAdminViewSet(viewsets.ModelViewSet):
    queryset = Withdraw.objects.all()
    serializer_class = WithdrawSerializer

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        withdraw = get_object_or_404(Withdraw, pk=pk)
        if withdraw.status != 'pending':
            return Response({"detail": "Cannot approve withdraw"}, status=status.HTTP_400_BAD_REQUEST)
        withdraw.status = 'approved'
        withdraw.save()
        return Response({"detail": "Withdraw approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        withdraw = get_object_or_404(Withdraw, pk=pk)
        if withdraw.status != 'approved':
            return Response({"detail": "Cannot pay withdraw before approval"}, status=status.HTTP_400_BAD_REQUEST)

        # создаём запись LedgerEntry
        balance_before = 1000  # тут можно реально брать баланс пользователя
        balance_after = balance_before - withdraw.amount
        ledger = LedgerEntry.objects.create(
            user=withdraw.user,
            type='withdraw_paid',
            amount=withdraw.amount,
            balance_before=balance_before,
            balance_after=balance_after,
            meta={"withdraw_id": withdraw.id}
        )
        withdraw.status = 'paid'
        withdraw.ledger_entry = ledger
        withdraw.save()
        return Response({"detail": "Withdraw paid"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        withdraw = get_object_or_404(Withdraw, pk=pk)
        if withdraw.status not in ['pending', 'approved']:
            return Response({"detail": "Cannot reject withdraw in current state"}, status=status.HTTP_400_BAD_REQUEST)

        withdraw.status = 'rejected'
        withdraw.save()
        # создаём запись LedgerEntry
        Ledger.objects.create(
            user=withdraw.user,
            type='withdraw_reject',
            amount=withdraw.amount,
            balance_before=1000,
            balance_after=1000,
            meta={"withdraw_id": withdraw.id}
        )
        return Response({"detail": "Withdraw rejected"}, status=status.HTTP_200_OK)


class LedgerEntryAdminViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ledger.objects.all().order_by('-created_at')
    serializer_class = LedgerEntrySerializer
