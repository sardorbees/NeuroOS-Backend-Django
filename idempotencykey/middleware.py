from django.utils import timezone
from django.http import JsonResponse
from .models import IdempotencyKey
from .utils import calculate_request_hash
import json
from datetime import timedelta
from rest_framework_simplejwt.authentication import JWTAuthentication

class IdempotencyMiddleware:
    """
    Middleware for centralized idempotency handling as per Section 12 of the spec.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method not in ('POST', 'PATCH', 'PUT'):
            return self.get_response(request)

        key_value = request.headers.get('Idempotency-Key')
        if not key_value:
            return self.get_response(request)

        # Force authentication for JWT if not already authenticated
        if not request.user.is_authenticated:
            try:
                auth = JWTAuthentication().authenticate(request)
                if auth:
                    request.user, _ = auth
            except Exception:
                pass

        if not request.user.is_authenticated:
            return self.get_response(request)

        # Normalize body for hashing
        try:
            if request.body:
                body = json.loads(request.body)
            else:
                body = {}
        except Exception:
            body = {}

        request_hash = calculate_request_hash(request.method, request.path, body)
        endpoint = f"{request.method} {request.path}"

        try:
            obj = IdempotencyKey.objects.get(user=request.user, key=key_value)
            
            # Check if expired
            if obj.expires_at < timezone.now():
                obj.delete()
                raise IdempotencyKey.DoesNotExist()

            # Key exists, check hash
            if obj.request_hash != request_hash:
                return JsonResponse(
                    {"code": "IDEMPOTENCY_CONFLICT", "message": "Idempotency key reused with different request content"},
                    status=409
                )

            # Hash matches, return saved response if available
            if obj.status_code:
                return JsonResponse(obj.response_data, status=obj.status_code)
            
            return JsonResponse(
                {"code": "IDEMPOTENCY_IN_PROGRESS", "message": "Request with this key is currently being processed"},
                status=409
            )

        except IdempotencyKey.DoesNotExist:
            expires_at = timezone.now() + timedelta(hours=72)
            obj = IdempotencyKey.objects.create(
                user=request.user,
                key=key_value,
                endpoint=endpoint,
                request_hash=request_hash,
                expires_at=expires_at
            )
            request._idempotency_obj = obj

        response = self.get_response(request)

        # Save response for next time
        if hasattr(request, '_idempotency_obj'):
            obj = request._idempotency_obj
            try:
                data = {}
                if hasattr(response, 'data'):
                    data = response.data
                elif hasattr(response, 'content'):
                    try:
                        data = json.loads(response.content)
                    except:
                        data = {"content": str(response.content)}
                
                # Robust serialization for UUIDs/datetimes
                obj.response_data = json.loads(json.dumps(data, default=str))
                obj.status_code = response.status_code
                obj.save()
            except Exception:
                pass

        return response