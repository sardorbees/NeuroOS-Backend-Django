from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.exceptions import (
    NotAuthenticated,
    AuthenticationFailed,
    PermissionDenied,
    ValidationError as DRFValidationError,
    Throttled,
)
from django.http import Http404


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)

    if isinstance(exc, (NotAuthenticated, AuthenticationFailed)):
        return Response(
            {"code": "UNAUTHORIZED", "message": str(exc)},
            status=401,
        )

    if isinstance(exc, PermissionDenied):
        return Response(
            {"code": "FORBIDDEN", "message": str(exc)},
            status=403,
        )

    if isinstance(exc, DRFValidationError):
        return Response(
            {"code": "VALIDATION_ERROR", "message": "Validation error"},
            status=422,
        )

    if isinstance(exc, Http404):
        return Response(
            {"code": "NOT_FOUND", "message": "Not found"},
            status=404,
        )

    if isinstance(exc, Throttled):
        return Response(
            {"code": "RATE_LIMITED", "message": "Too many requests"},
            status=429,
        )

    if response is not None and hasattr(exc, "default_code"):
        return Response(
            {
                "code": exc.default_code,
                "message": str(exc.default_detail),
            },
            status=response.status_code,
        )

    return response
