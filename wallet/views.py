from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework import status
from django.shortcuts import get_object_or_404
from .serializers import WithdrawRequestSerializer, WithdrawalSerializer
from .models import Withdrawal
from .services import withdraw_request, approve_withdrawal, reject_withdrawal, pay_withdrawal, WithdrawalExists, InsufficientFunds, InvalidWithdrawalState


class WithdrawRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = WithdrawRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            withdrawal = withdraw_request(request.user, serializer.validated_data["amount"])
        except WithdrawalExists:
            return Response({"detail": "WITHDRAWAL_EXISTS"}, status=status.HTTP_409_CONFLICT)
        except InsufficientFunds:
            return Response({"detail": "INSUFFICIENT_FUNDS"}, status=status.HTTP_409_CONFLICT)

        return Response(WithdrawalSerializer(withdrawal).data)


class AdminApproveWithdrawalView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, id):
        withdrawal = get_object_or_404(Withdrawal, id=id)
        try:
            approve_withdrawal(withdrawal, request.user)
        except InvalidWithdrawalState as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"status": "approved"})


class AdminRejectWithdrawalView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, id):
        withdrawal = get_object_or_404(Withdrawal, id=id)
        try:
            reject_withdrawal(withdrawal, request.user)
        except InvalidWithdrawalState as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"status": "rejected"})


class AdminPayWithdrawalView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, id):
        withdrawal = get_object_or_404(Withdrawal, id=id)
        try:
            pay_withdrawal(withdrawal, request.user)
        except InvalidWithdrawalState as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"status": "paid"})

from rest_framework import generics, permissions
from .models import WalletHistory
from .serializers import WalletHistorySerializer
from .pagination import WalletHistoryCursorPagination

class WalletHistoryListView(generics.ListAPIView):
    serializer_class = WalletHistorySerializer
    pagination_class = WalletHistoryCursorPagination
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        types = [
            'task_hold', 'task_release',
            'withdraw_hold', 'withdraw_release', 'withdraw_paid',
            'admin_correction'
        ]
        return WalletHistory.objects.filter(user=user, type__in=types)

# wallet/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import WithdrawSerializer
from .services import withdraw


class WithdrawAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = WithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        withdraw(
            user=request.user,
            amount=serializer.validated_data["amount"],
        )

        return Response({"status": "ok"})

