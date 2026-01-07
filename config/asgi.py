import os
from django.core.asgi import get_asgi_application
from config.neuroos_fastapi.main import app as fastapi_app  # импорт FastAPI приложения
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.routing import Mount
from starlette.applications import Starlette

# Указываем путь к Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroos.settings')

# Стандартный Django ASGI
django_asgi_app = get_asgi_application()

# Объединяем Django и FastAPI
app = Starlette(
    routes=[
        Mount("/", app=fastapi_app),  # FastAPI теперь на /
        Mount("/admin", app=WSGIMiddleware(django_asgi_app)),  # Django admin на /admin
    ]
)
