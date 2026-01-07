from django.utils.deprecation import MiddlewareMixin
from rest_framework.response import Response
from .models import IdempotencyKey
from .utils import calculate_request_hash
import json
from rest_framework import status

class IdempotencyMiddleware(MiddlewareMixin):
    """
    Middleware для проверки Idempotency-Key на всех POST/PUT/PATCH запросах.
    Работает с DRF Response.
    """

    HEADER_NAME = 'HTTP_IDEMPOTENCY_KEY'  # Django автоматически делает заголовки верхнего регистра + HTTP_

    def process_request(self, request):
        # Работает только для POST/PUT/PATCH
        if request.method not in ('POST', 'PUT', 'PATCH'):
            return None

        key_value = request.META.get(self.HEADER_NAME)
        if not key_value:
            return None  # Ключ не передан → идем дальше

        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return None  # Можно сделать блокировку для анонимных, если нужно

        # Парсим тело запроса
        try:
            body = request.body.decode('utf-8')
            if body:
                body = json.loads(body)
            else:
                body = {}
        except Exception:
            body = {}

        # Вычисляем request_hash
        request_hash = calculate_request_hash(request.method, request.path, body)

        # Проверяем существующий ключ
        try:
            obj = IdempotencyKey.objects.get(user=user, key=key_value)
            if obj.request_hash != request_hash:
                # Хэш отличается → конфликт, возвращаем правильный HTTP статус
                return Response(
                    {"detail": "IDEMPOTENCY_CONFLICT"},
                    status=status.HTTP_409_CONFLICT
                )
            # Хэш совпал → возвращаем сохранённый ответ
            return Response(obj.response_body, status=obj.response_status)
        except IdempotencyKey.DoesNotExist:
            # Новый ключ → создаём объект
            obj = IdempotencyKey.objects.create(
                user=user,
                key=key_value,
                request_hash=request_hash,
                request_method=request.method,
                request_path=request.path,
                request_body=body
            )
            request._idempotency_obj = obj
            return Response({"detail": "IDEMPOTENCY_CONFLICT"}, status=status.HTTP_409_CONFLICT)

    def process_response(self, request, response):
        """
        Сохраняем результат выполнения view в IdempotencyKey
        """
        obj = getattr(request, '_idempotency_obj', None)
        if obj:
            try:
                # Если DRF Response
                data = getattr(response, 'data', None)
                status_code = getattr(response, 'status_code', 200)
                obj.response_body = data if data is not None else {}
                obj.response_status = status_code
                obj.save()
            except Exception:
                pass
        return response