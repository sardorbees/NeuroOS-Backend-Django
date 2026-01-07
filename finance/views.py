from decimal import Decimal
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .services import MoneyService
from .serializers import BalanceSerializer, LedgerSerializer
from .models import Ledger


from decimal import Decimal
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Balance
from .serializers import BalanceSerializer


class BalanceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        balance, _ = Balance.objects.get_or_create(
            user=request.user,
            defaults={"amount": Decimal("0")},
        )
        return Response(BalanceSerializer(balance).data)


from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .services import MoneyService
from .serializers import MoneyOperationSerializer
from .models import Ledger


class DepositView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MoneyOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data["amount"]

        ledger = MoneyService.apply(
            user_id=request.user.id,
            amount=amount,
            operation=Ledger.Operation.DEPOSIT,
            reference="api-deposit",
        )

        return Response(
            {"ledger_id": ledger.id},
            status=status.HTTP_201_CREATED,
        )


class WithdrawView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MoneyOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data["amount"]

        ledger = MoneyService.apply(
            user_id=request.user.id,
            amount=-amount,
            operation=Ledger.Operation.WITHDRAW,
            reference="api-withdraw",
        )

        return Response(
            {"ledger_id": ledger.id},
            status=status.HTTP_201_CREATED,
        )