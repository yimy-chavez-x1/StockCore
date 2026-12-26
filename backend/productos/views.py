# todos pueden ver los productos pero solo el admin los modifica

from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from usuarios.permissions import EsAdminOSoloLectura

from .models import Categoria, Producto
from .serializers import (
    MAX_STOCK,
    AjusteStockSerializer,
    CategoriaSerializer,
    ProductoSerializer,
)


# ModelViewSet ya trae listar, ver, crear, editar y borrar
class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [EsAdminOSoloLectura]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detail': 'No se puede eliminar: tiene productos asociados.'})


class ProductoViewSet(viewsets.ModelViewSet):
    # trae la categoria en la misma consulta
    queryset = Producto.objects.select_related('categoria')
    serializer_class = ProductoSerializer
    permission_classes = [EsAdminOSoloLectura]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detail': 'No se puede eliminar: tiene ventas registradas.'})

    @action(detail=True, methods=['post'], url_path='ajustar-stock')
    def ajustar_stock(self, request, pk=None):
        datos = AjusteStockSerializer(data=request.data)
        datos.is_valid(raise_exception=True)

        with transaction.atomic():
            # bloquea el producto por si lo estan vendiendo al mismo tiempo
            producto = get_object_or_404(Producto.objects.select_for_update(), pk=pk)
            nuevo = producto.stock_actual + datos.validated_data['cantidad']
            if nuevo < 0:
                raise ValidationError({
                    'cantidad': [f'Solo hay {producto.stock_actual} unidades en stock.'],
                })
            if nuevo > MAX_STOCK:
                raise ValidationError({'cantidad': [f'El stock máximo es {MAX_STOCK}.']})
            producto.stock_actual = nuevo
            producto.save(update_fields=['stock_actual'])

        return Response(ProductoSerializer(producto).data)
