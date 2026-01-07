# audit/middleware.py
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponse
from audit.models import AuditLog

class AuditAuthMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        if response.status_code in [401, 403]:
            user = request.user if request.user.is_authenticated else None
            AuditLog.objects.create(
                user=user,
                action_type='auth',
                meta={
                    'path': request.path,
                    'method': request.method,
                    'status_code': response.status_code,
                    'remote_addr': request.META.get('REMOTE_ADDR')
                }
            )
        return response
