from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TransaccionViewSet, CategoriaViewSet, DashboardViewSet

router = DefaultRouter()
router.register(r'transactions', TransaccionViewSet)
router.register(r'categories', CategoriaViewSet)
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
]