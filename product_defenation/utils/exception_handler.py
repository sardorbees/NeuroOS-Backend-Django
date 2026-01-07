# utils/exception_handler.py
from rest_framework.views import exception_handler
from rest_framework.response import Response

ERROR_CODES = {
    'IDEMPOTENCY_CONFLICT': 409,
    'INSUFFICIENT_FUNDS': 402,
    'INVALID_STATE_TRANSITION': 400,
    'FORBIDDEN': 403,
    'NOT_FOUND': 404,
    'UNAUTHORIZED': 401,
    'VALIDATION_ERROR': 400,
}

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        code = getattr(exc, 'default_code', None)
        if code in ERROR_CODES:
            response.status_code = ERROR_CODES[code]
    return response
