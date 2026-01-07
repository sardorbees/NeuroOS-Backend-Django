from django.urls import path
from .views import TaskHoldView

urlpatterns = [
    path('tasks/hold/', TaskHoldView.as_view(), name='task-hold'),
]
