# revisa los datos de productos y los pasa a json

from rest_framework import serializers

from .models import Categoria, Producto

MAX_STOCK = 100000  # máximo de unidades por producto


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    stock_bajo = serializers.BooleanField(read_only=True)

    class Meta:
        model = Producto
        fields = [
            'id', 'nombre', 'sku', 'descripcion', 'precio', 'stock_actual',
            'stock_minimo', 'categoria', 'categoria_nombre', 'stock_bajo',
        ]

    def update(self, instance, validated_data):
        # aca no se cambia el stock, si justo se vende algo mientras editan
        # se guardaria el stock viejo. para eso esta ajustar-stock
        validated_data.pop('stock_actual', None)
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)
        # guarda solo lo que se edito
        instance.save(update_fields=list(validated_data))
        return instance


class AjusteStockSerializer(serializers.Serializer):
    """positivo suma stock y negativo resta"""

    cantidad = serializers.IntegerField()

    def validate_cantidad(self, value):
        if value == 0:
            raise serializers.ValidationError('La cantidad no puede ser 0.')
        return value
