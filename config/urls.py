from django.urls import re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

...

schema_view = get_schema_view(
   openapi.Info(
      title="Snippets API",
      default_version='v1',
      description="Test description",
      terms_of_service="https://www.google.com/policies/terms/",
      contact=openapi.Contact(email="contact@snippets.local"),
      license=openapi.License(name="BSD License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path("api/wallet/", include('wallet.urls')),
    path("api/product_defenation/", include('product_defenation.urls')),
    path("api/audit/", include('audit.urls')),
    path("api/api_errors/", include('api_errors.urls')),
    path("api/idempotencykey/", include('idempotencykey.urls')),
    path("api/concurrency/", include('concurrency.urls')),
    path("api/order/", include('order.urls')),
    path("api/tasks/", include('tasks.urls')),
    path("api/data_model/", include('data_model.urls')),
    path("api/finance/", include('finance.urls')),
    path("api/ledger_wallet/", include('ledger_wallet.urls')),
    # path("api/v1/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    # path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path('api/v1/auth/', include('authentication.urls')),
]
