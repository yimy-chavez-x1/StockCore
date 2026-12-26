# rutas principales, de aca se reparte a cada app

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('usuarios.urls')),
    path('api/', include('usuarios.urls_gestion')),
    path('api/', include('productos.urls')),
    path('api/', include('ventas.urls')),
]
