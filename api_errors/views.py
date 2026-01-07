# api_errors/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .errors import ErrorCode


class ErrorListAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(
            {
                "errors": [
                    code
                    for code in dir(ErrorCode)
                    if code.isupper()
                ]
            }
        )
