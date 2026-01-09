from django.urls import path
from .views import (
    WalletHistoryView, WithdrawalRequestView, 
    AdminWithdrawalApproveView, AdminWithdrawalPayView, AdminWithdrawalRejectView
)

urlpatterns = [
    path('wallet/history', WalletHistoryView.as_view(), name='wallet-history'),
    path('wallet/withdraw', WithdrawalRequestView.as_view(), name='wallet-withdraw'),
    path('admin/withdrawals/<int:id>/approve', AdminWithdrawalApproveView.as_view(), name='admin-withdrawal-approve'),
    path('admin/withdrawals/<int:id>/pay', AdminWithdrawalPayView.as_view(), name='admin-withdrawal-pay'),
    path('admin/withdrawals/<int:id>/reject', AdminWithdrawalRejectView.as_view(), name='admin-withdrawal-reject'),
]
