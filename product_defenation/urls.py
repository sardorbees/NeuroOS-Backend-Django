from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WithdrawAdminViewSet, LedgerEntryAdminViewSet

router = DefaultRouter()
router.register(r'withdraws', WithdrawAdminViewSet, basename='withdraw')
router.register(r'ledger-entries', LedgerEntryAdminViewSet, basename='ledgerentry')

urlpatterns = [
    path('admin/', include(router.urls)),
]
