# api/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .mixins import IdempotencyMixin

class ExampleAPIView(IdempotencyMixin, APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # Проверка idempotency
        resp = self.handle_idempotency(request)
        if resp:
            return resp

        # --- Основная логика запроса ---
        data = {
            "message": "Success!",
            "input": request.data
        }

        response = Response(data, status=status.HTTP_200_OK)
        return self.save_idempotency_response(response)
