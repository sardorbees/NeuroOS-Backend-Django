from rest_framework.exceptions import APIException
from .errors import ErrorCode


class BaseAPIException(APIException):
    status_code = 400
    default_code = "ERROR"
    default_detail = "Error"

    def __init__(self, message=None):
        if message:
            self.default_detail = message
        super().__init__(self.default_detail)

class UnauthorizedError(BaseAPIException):
    status_code = 401
    default_code = ErrorCode.UNAUTHORIZED
    default_detail = "Authentication required"


class ForbiddenError(BaseAPIException):
    status_code = 403
    default_code = ErrorCode.FORBIDDEN
    default_detail = "Access forbidden"


class ValidationAPIError(BaseAPIException):
    status_code = 422
    default_code = ErrorCode.VALIDATION_ERROR
    default_detail = "Validation error"


class NotFoundAPIError(BaseAPIException):
    status_code = 404
    default_code = ErrorCode.NOT_FOUND
    default_detail = "Not found"


class IdempotencyConflictError(BaseAPIException):
    status_code = 409
    default_code = ErrorCode.IDEMPOTENCY_CONFLICT
    default_detail = "Idempotency conflict"


class TaskTakenError(BaseAPIException):
    status_code = 409
    default_code = ErrorCode.TASK_TAKEN
    default_detail = "Task already taken"


class InsufficientFundsError(BaseAPIException):
    status_code = 409
    default_code = ErrorCode.INSUFFICIENT_FUNDS
    default_detail = "Insufficient funds"


class WithdrawalExistsError(BaseAPIException):
    status_code = 409
    default_code = ErrorCode.WITHDRAWAL_EXISTS
    default_detail = "Withdrawal already exists"


class InvalidStateTransitionError(BaseAPIException):
    status_code = 409
    default_code = ErrorCode.INVALID_STATE_TRANSITION
    default_detail = "Invalid state transition"


class RateLimitedError(BaseAPIException):
    status_code = 429
    default_code = ErrorCode.RATE_LIMITED
    default_detail = "Too many requests"
