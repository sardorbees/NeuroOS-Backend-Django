from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Ledger, Withdrawal
from .serializers import LedgerSerializer, WithdrawalSerializer
from .services import (
    withdraw_request, approve_withdrawal, reject_withdrawal, 
    pay_withdrawal, WalletServiceError, InsufficientFunds, 
    WithdrawalExists, InvalidWithdrawalState
)

class WalletHistoryView(generics.ListAPIView):
    """GET /api/v1/wallet/history"""
    serializer_class = LedgerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Ledger.objects.filter(user=self.request.user).order_by('-created_at')

class WithdrawalRequestView(APIView):
    """POST /api/v1/wallet/withdraw"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        amount = request.data.get('amount')
        try:
            withdrawal = withdraw_request(request.user, amount)
            return Response(WithdrawalSerializer(withdrawal).data, status=status.HTTP_201_CREATED)
        except WithdrawalExists:
            return Response({"code": "WITHDRAWAL_EXISTS", "message": "Active withdrawal exists"}, status=status.HTTP_409_CONFLICT)
        except InsufficientFunds:
            return Response({"code": "INSUFFICIENT_FUNDS", "message": "Insufficient balance"}, status=status.HTTP_409_CONFLICT)
        except WalletServiceError as e:
            return Response({"code": "WALLET_ERROR", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class AdminWithdrawalApproveView(APIView):
    """POST /api/v1/admin/withdrawals/{id}/approve"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            withdrawal = approve_withdrawal(id, request.user)
            return Response(WithdrawalSerializer(withdrawal).data)
        except InvalidWithdrawalState as e:
            return Response({"code": "INVALID_STATE", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"code": "ERROR", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class AdminWithdrawalPayView(APIView):
    """POST /api/v1/admin/withdrawals/{id}/pay"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            withdrawal = pay_withdrawal(id, request.user)
            return Response(WithdrawalSerializer(withdrawal).data)
        except InvalidWithdrawalState as e:
            return Response({"code": "INVALID_STATE", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"code": "ERROR", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class AdminWithdrawalRejectView(APIView):
    """POST /api/v1/admin/withdrawals/{id}/reject"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            withdrawal = reject_withdrawal(id, request.user)
            return Response(WithdrawalSerializer(withdrawal).data)
        except InvalidWithdrawalState as e:
            return Response({"code": "INVALID_STATE", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"code": "ERROR", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

