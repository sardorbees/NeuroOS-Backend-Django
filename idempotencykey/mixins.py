# api/mixins.py
from rest_framework.response import Response
from rest_framework import status
from .models import IdempotencyKey
from .utils import calculate_request_hash

class IdempotencyMixin:
    def handle_idempotency(self, request, key_name='Idempotency-Key'):
        key_value = request.headers.get(key_name)
        if not key_value:
            return None

        request_hash = calculate_request_hash(request.method, request.path, request.data)
        user = request.user

        try:
            obj = IdempotencyKey.objects.get(user=user, key=key_value)
            if obj.request_hash != request_hash:
                return Response({"detail": "IDEMPOTENCY_CONFLICT"}, status=status.HTTP_409_CONFLICT)
            return Response(obj.response_body, status=obj.response_status)
        except IdempotencyKey.DoesNotExist:
            obj = IdempotencyKey.objects.create(
                user=user,
                key=key_value,
                request_hash=request_hash,
                request_method=request.method,
                request_path=request.path,
                request_body=request.data
            )
            request._idempotency_obj = obj
            return None

    def save_idempotency_response(self, response):
        obj = getattr(self.request, '_idempotency_obj', None)
        if obj:
            obj.response_status = response.status_code
            obj.response_body = response.data
            obj.save()
        return response
