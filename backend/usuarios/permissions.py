# permisos segun el rol

from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import Perfil


class EsAdmin(BasePermission):
    """solo admin, el rol se saca de la base y no del token"""

    message = 'Solo un administrador puede realizar esta acción.'

    def has_permission(self, request, view):
        perfil = getattr(request.user, 'perfil', None)
        return perfil is not None and perfil.rol == Perfil.Rol.ADMIN


class EsAdminOSoloLectura(EsAdmin):
    """todos pueden ver pero solo el admin modifica"""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return super().has_permission(request, view)
