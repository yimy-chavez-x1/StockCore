# rutas de login y registro, van con /api/auth/

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import LoginView, MiUsuarioView, RegistroView

urlpatterns = [
    path('register/', RegistroView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', TokenRefreshView.as_view(), name='refresh'),
    path('me/', MiUsuarioView.as_view(), name='me'),
]
