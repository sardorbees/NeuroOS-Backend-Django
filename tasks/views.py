from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework import status

from .models import Task
from .serializers import TaskSerializer
from .services import RBACService


# Создание задачи (для SYSTEM, ADMIN, EXECUTOR)
class TaskCreateView(generics.CreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        try:
            task = RBACService.create_task(
                user=user,
                title=serializer.validated_data['title'],
                description=serializer.validated_data['description'],
                assigned_to=serializer.validated_data.get('assigned_to')
            )
            serializer.instance = task
        except PermissionError as e:
            return Response({'detail': str(e)}, status=status.HTTP_403_FORBIDDEN)


# Просмотр всех задач (только ADMIN и EXECUTOR)
class TaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'SYSTEM':
            # SYSTEM не имеет доступа к списку задач
            return Task.objects.none()
        return Task.objects.all()


# Обновление задачи
class TaskUpdateView(generics.UpdateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Task.objects.all()

    def perform_update(self, serializer):
        user = self.request.user
        task = self.get_object()
        try:
            RBACService.update_task(user, task, **serializer.validated_data)
        except PermissionError as e:
            return Response({'detail': str(e)}, status=status.HTTP_403_FORBIDDEN)


# Удаление задачи
class TaskDeleteView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Task.objects.all()

    def perform_destroy(self, instance):
        user = self.request.user
        try:
            RBACService.delete_task(user, instance)
        except PermissionError as e:
            return Response({'detail': str(e)}, status=status.HTTP_403_FORBIDDEN)
