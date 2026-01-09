from django.urls import path
from .views import (
    TaskFeedView, TaskTakeView, TaskSubmitView, 
    SystemTaskCreateView, AdminTaskReviewView
)

urlpatterns = [
    path('tasks/feed', TaskFeedView.as_view(), name='task-feed'),
    path('tasks/<uuid:id>/take', TaskTakeView.as_view(), name='task-take'),
    path('tasks/<uuid:id>/submit', TaskSubmitView.as_view(), name='task-submit'),
    path('system/tasks', SystemTaskCreateView.as_view(), name='system-tasks'),
    path('admin/tasks/<uuid:id>/review', AdminTaskReviewView.as_view(), name='admin-task-review'),
]
