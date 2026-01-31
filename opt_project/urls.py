from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from testapp.views import StudentViewSet, SubjectViewSet


# 🔹 Swagger
schema_view = get_schema_view(
    openapi.Info(
        title="ОРТ Online Test API",
        default_version='v1',
        description="ОРТ онлайн тест платформасынын API документациясы",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

# 🔹 DRF Router (БИР ГАНА ЖЕР)
router = DefaultRouter()
router.register(r'students', StudentViewSet, basename='student')
router.register(r'subjects', SubjectViewSet, basename='subject')

urlpatterns = [
    path('admin/', admin.site.urls),

    # HTML + function views
    path('', include('testapp.urls')),

    # API
    path('api/', include(router.urls)),

    # Swagger
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),
]