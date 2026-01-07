# urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, TaskViewSet, WithdrawalViewSet, LedgerViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'tasks', TaskViewSet)
router.register(r'withdrawals', WithdrawalViewSet)
router.register(r'ledger', LedgerViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
