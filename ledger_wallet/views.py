from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import LedgerEntry, Wallet
from .serializers import LedgerEntrySerializer, WalletSerializer

class LedgerEntryViewSet(viewsets.ModelViewSet):
    queryset = LedgerEntry.objects.all().order_by('-created_at')
    serializer_class = LedgerEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LedgerEntry.objects.filter(user=self.request.user).order_by('-created_at')

class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)
