# productos en el panel /admin

from django.contrib import admin

from .models import Categoria, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    search_fields = ['nombre']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'sku', 'categoria', 'precio', 'stock_actual', 'stock_minimo']
    list_filter = ['categoria']
    search_fields = ['nombre', 'sku']
