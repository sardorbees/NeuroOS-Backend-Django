from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from .models import Task
from .services import FinanceService, InvalidStateTransition
from .serializers import TaskHoldSerializer, LedgerSerializer

class TaskHoldView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = TaskHoldSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']
        amount = serializer.validated_data['amount']
        user_id = request.user.id

        try:
            ledger_entry = FinanceService.hold_task(
                user_id=user_id,
                task_id=task_id,
                amount=amount
            )
        except InvalidStateTransition as e:
            return Response({"detail": str(e)}, status=status.HTTP_409_CONFLICT)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Возвращаем созданную запись
        return Response(LedgerSerializer(ledger_entry).data, status=status.HTTP_201_CREATED)
