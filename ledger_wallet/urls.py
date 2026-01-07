from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LedgerEntryViewSet, WalletViewSet

router = DefaultRouter()
router.register(r'ledger', LedgerEntryViewSet, basename='ledger')
router.register(r'wallet', WalletViewSet, basename='wallet')

urlpatterns = [
    path('', include(router.urls)),
]
