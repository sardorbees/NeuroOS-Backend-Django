import uuid
from datetime import datetime, timedelta, UTC
from os import getenv

from jose import jwt, exceptions
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from data_model.models import User


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    expire = (
        datetime.now(UTC) + expires_delta
        if expires_delta
        else datetime.now(UTC) + timedelta(minutes=60)
    )

    to_encode.update({
        "exp": expire,
        "token_type": "access",
    })

    return jwt.encode(
        to_encode,
        getenv("JWT_SECRET_KEY"),
        algorithm=getenv("JWT_ALGORITHM")
    )


def create_refresh_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(
            minutes=int(getenv("JWT_REFRESH_TOKEN_EXPIRE_TIME", 10080))
        )

    to_encode.update({
        "exp": expire,
        "token_type": "refresh"
    })

    return jwt.encode(
        to_encode,
        getenv("JWT_SECRET_KEY"),
        algorithm=getenv("JWT_ALGORITHM", "HS256")
    )


def verify_refresh_token(token: str) -> uuid.UUID:
    try:
        payload = jwt.decode(
            token,
            getenv("JWT_SECRET_KEY"),
            algorithms=[getenv("JWT_ALGORITHM")],
        )
    except exceptions.JWTError:
        raise AuthenticationFailed("Invalid refresh token")

    user_id = payload.get("sub")
    token_type = payload.get("token_type")

    if not user_id or token_type != "refresh":
        raise AuthenticationFailed("Invalid refresh token")

    try:
        return uuid.UUID(user_id)
    except ValueError:
        raise AuthenticationFailed("Invalid user id")

class JWTAuthentication(BaseAuthentication):

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return None

        token = auth_header.split(" ")[1]

        try:
            payload = jwt.decode(
                token,
                getenv("JWT_SECRET_KEY"),
                algorithms=[getenv("JWT_ALGORITHM")],
            )
        except exceptions.JWTError:
            raise AuthenticationFailed("Invalid token")

        if payload.get("token_type") != "access":
            raise AuthenticationFailed("Invalid access token")

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationFailed("Invalid token")

        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise AuthenticationFailed("Invalid user id")

        try:
            user = User.objects.get(id=user_uuid)
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")
        return (user, None)
