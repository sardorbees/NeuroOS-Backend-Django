from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)


class TokenSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)
    code = serializers.CharField(max_length=6)


class RefreshTokenSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()
