# ventas en el panel /admin, solo para mirar

from django.contrib import admin

from .models import DetalleVenta, Venta


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    """no se puede crear ni borrar aca porque el stock quedaria malo"""

    list_display = ['id', 'fecha', 'vendedor', 'total', 'anulada_en', 'anulada_por']
    inlines = [DetalleVentaInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
