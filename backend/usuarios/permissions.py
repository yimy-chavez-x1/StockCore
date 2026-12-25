from rest_framework.permissions import BasePermission

from .models import Perfil


class EsAdmin(BasePermission):
    """Solo usuarios con rol admin. El rol se lee de la base, no del token."""

    message = 'Solo un administrador puede realizar esta acción.'

    def has_permission(self, request, view):
        perfil = getattr(request.user, 'perfil', None)
        return perfil is not None and perfil.rol == Perfil.Rol.ADMIN
