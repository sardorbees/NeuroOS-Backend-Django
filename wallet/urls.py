from django.urls import path
from .views import WithdrawRequestView, AdminApproveWithdrawalView, AdminRejectWithdrawalView, AdminPayWithdrawalView, WalletHistoryListView, WithdrawAPIView

urlpatterns = [
    path('wallet/withdraw/', WithdrawRequestView.as_view(), name='withdraw-request'),
    path('wallet/history/', WalletHistoryListView.as_view(), name='wallet-history'),
    path("withdraw/", WithdrawAPIView.as_view(), name="wallet-withdraw"),
    path('wallet/admin/withdrawals/<int:id>/approve/', AdminApproveWithdrawalView.as_view(), name='admin-approve-withdrawal'),
    path('wallet/admin/withdrawals/<int:id>/reject/', AdminRejectWithdrawalView.as_view(), name='admin-reject-withdrawal'),
    path('wallet/admin/withdrawals/<int:id>/pay/', AdminPayWithdrawalView.as_view(), name='admin-pay-withdrawal'),
]
