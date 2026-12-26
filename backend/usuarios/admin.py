# usuarios en el panel /admin

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import Perfil

User = get_user_model()


class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False


admin.site.unregister(User)


@admin.register(User)
class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]
    list_display = ['username', 'email', 'perfil', 'is_active']
    list_select_related = ['perfil']

    def get_inlines(self, request, obj):
        # al crear no se muestra porque la señal ya crea el perfil
        return super().get_inlines(request, obj) if obj else []
