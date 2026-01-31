from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import permissions

from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from .views import (
    StudentViewSet,
    SubjectViewSet,
    PaymentViewSet,
    QuestionViewSet,
    test_view,

    # 🔹 API function views
    api_register,
    api_payment,
    api_subjects,
    api_questions,
    api_result,
)

from . import views


# =========================
# DRF ROUTER
# =========================
router = DefaultRouter()
router.register(r'students', StudentViewSet, basename='student')
router.register(r'subjects', SubjectViewSet, basename='subject')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'questions', QuestionViewSet, basename='question')

urlpatterns = router.urls


# =========================
# SWAGGER CONFIG
# =========================
schema_view = get_schema_view(
    openapi.Info(
        title="OPT Online Test API",
        default_version='v1',
        description="ОРТ онлайн тест системасы үчүн API документация",
        contact=openapi.Contact(email="support@opt-test.kg"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


# =========================
# URLPATTERNS
# =========================
urlpatterns = [
    # =========================
    # HTML БЕТТЕР
    # =========================
    path('', views.register, name='register'),
    path('payment/', views.payment, name='payment'),
    path('subjects/', views.subjects, name='subjects'),
    path('test/<str:subject_name>/', test_view, name='test'),
    path('test_all/', views.test_all_view, name='test_all'),
    path('results/', views.results_view, name='results'),

    # =========================
    # API ENDPOINTS
    # =========================
    path('api/', include(router.urls)),

    path('api/register/', api_register, name='api_register'),
    path('api/payment/', api_payment, name='api_payment'),
    path('api/subjects/', api_subjects, name='api_subjects'),
    path('api/questions/<int:subject_id>/', api_questions, name='api_questions'),
    path('api/result/<int:student_id>/', api_result, name='api_result'),

    # =========================
    # SWAGGER / REDOC
    # =========================
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),
]