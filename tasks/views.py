from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import get_user_model

from .models import Task, TaskState
from .serializers import TaskSerializer
from .services import (
    take_task, submit_task, system_create_task, admin_review_task, InvalidTaskTransition
)
from .auth_utils import validate_telegram_data, get_tokens_for_user

User = get_user_model()

class TelegramAuthView(APIView):
    """POST /api/v1/auth/telegram"""
    permission_classes = [AllowAny]

    def post(self, request):
        init_data = request.data.get('initData')
        user_data = validate_telegram_data(init_data)
        
        if not user_data:
            return Response(
                {"code": "UNAUTHORIZED", "message": "Invalid Telegram data"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        tg_id = user_data.get('id')
        username = user_data.get('username', f"user_{tg_id}")
        
        user, created = User.objects.get_or_create(
            telegram_id=tg_id,
            defaults={
                'username': username,
                'first_name': user_data.get('first_name', ''),
                'last_name': user_data.get('last_name', ''),
            }
        )

        tokens = get_tokens_for_user(user)
        return Response(tokens)

class TaskFeedView(generics.ListAPIView):
    """GET /api/v1/tasks/feed"""
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(state=TaskState.AVAILABLE).order_by('-created_at')

class TaskTakeView(APIView):
    """POST /api/v1/tasks/{id}/take"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            task = take_task(id, request.user)
            return Response(TaskSerializer(task).data)
        except InvalidTaskTransition as e:
            return Response({"code": "INVALID_STATE_TRANSITION", "message": str(e)}, status=status.HTTP_409_CONFLICT)
        except Exception as e:
            return Response({"code": "ERROR", "message": f"{type(e).__name__}: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

class TaskSubmitView(APIView):
    """POST /api/v1/tasks/{id}/submit"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            task = submit_task(id, request.user)
            return Response(TaskSerializer(task).data)
        except Exception as e:
            return Response({"code": "ERROR", "message": f"{type(e).__name__}: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

class SystemTaskCreateView(APIView):
    """POST /api/v1/system/tasks"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            task = system_create_task(
                title=request.data.get('title'),
                description=request.data.get('description'),
                price=request.data.get('price'),
                created_by=request.user,
                deadline_at=request.data.get('deadline_at')
            )
            return Response(TaskSerializer(task).data, status=status.HTTP_201_CREATED)
        except PermissionError as e:
            return Response({"code": "FORBIDDEN", "message": str(e)}, status=status.HTTP_403_FORBIDDEN)
        except Exception as e:
            return Response({"code": "ERROR", "message": f"{type(e).__name__}: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

class AdminTaskReviewView(APIView):
    """POST /api/v1/admin/tasks/{id}/review"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        action = request.data.get('action') # approve/reject
        try:
            task = admin_review_task(id, request.user, action)
            return Response(TaskSerializer(task).data)
        except Exception as e:
            return Response({"code": "ERROR", "message": f"{type(e).__name__}: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
