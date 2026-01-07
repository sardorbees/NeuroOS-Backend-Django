from django.urls import path
from .views import BalanceView, DepositView, WithdrawView

urlpatterns = [
    path("balance/", BalanceView.as_view()),
    path("deposit/", DepositView.as_view()),
    path("withdraw/", WithdrawView.as_view()),
]
