# api_errors/urls.py
from django.urls import path
from .views import ErrorListAPIView

urlpatterns = [
    path("errors/", ErrorListAPIView.as_view(), name="api-error-list"),
]
