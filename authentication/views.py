from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from data_model.models import User
from services.otp_services import OtpService
from utils.security import (
    create_access_token,
    create_refresh_token,
    verify_refresh_token
)
from utils.utils import generate_code
from .serializers import LoginSerializer, TokenSerializer, RefreshTokenSerializer

otp_service = OtpService()


class LoginView(GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='4/2m', block=True))
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone_number']
        user = User.get_by_phone_number(phone)

        if not user:
            return Response(
                {"message": "Siz bot orqali ro'yxatdan o'tmagansiz."},
                status=401
            )

        code = generate_code()
        otp_service.send_otp_by_telegram(user, code)

        return Response({"message": "Tasdiqlash kodi yuborildi"})


class TokenView(GenericAPIView):
    serializer_class = TokenSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone_number']
        code = serializer.validated_data['code']

        is_verified, user_data = otp_service.verify_code_telegram(phone, code)

        if not is_verified:
            raise ValidationError({"message": "Invalid or expired code"})

        user = User.get_by_phone_number(phone)
        if not user:
            raise NotFound("User not found")

        access_token = create_access_token({"sub": str(user.telegram_id)})
        refresh_token = create_refresh_token({"sub": str(user.telegram_id)})

        return Response({
            "access_token": access_token,
            "refresh_token": refresh_token
        })


class RefreshTokenView(GenericAPIView):
    serializer_class = RefreshTokenSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data['refresh_token']
        user_uuid = verify_refresh_token(token)

        new_access = create_access_token({"sub": str(user_uuid)})

        return Response({
            "access_token": new_access,
            "refresh_token": token
        })
