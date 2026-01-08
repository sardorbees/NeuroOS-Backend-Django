from django.urls import path
from .views import LoginView, TokenView, RefreshTokenView


urlpatterns = [
    path("login/", LoginView.as_view()),
    path("token/", TokenView.as_view()),
    path("refresh-token/", RefreshTokenView.as_view()),
]
