# rutas de ventas y dashboard

from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import DashboardView, VentaViewSet

router = SimpleRouter()
router.register('ventas', VentaViewSet, basename='venta')

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    *router.urls,
]
