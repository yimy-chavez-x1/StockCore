# revisa lo que se quiere vender y pasa las ventas a json

from rest_framework import serializers

from .models import DetalleVenta, Venta
from .services import registrar_venta


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    subtotal = serializers.IntegerField(read_only=True)

    class Meta:
        model = DetalleVenta
        fields = ['id', 'producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'subtotal']


class VentaSerializer(serializers.ModelSerializer):
    vendedor = serializers.CharField(source='vendedor.username', read_only=True)
    detalles = DetalleVentaSerializer(many=True, read_only=True)
    # queda en null si la venta no esta anulada
    anulada_por = serializers.CharField(source='anulada_por.username', read_only=True, allow_null=True)

    class Meta:
        model = Venta
        fields = ['id', 'fecha', 'vendedor', 'total', 'detalles', 'anulada_en', 'anulada_por']


class ItemSerializer(serializers.Serializer):
    producto = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1)


class CrearVentaSerializer(serializers.Serializer):
    """solo pide producto y cantidad, el precio se saca de la base"""

    items = ItemSerializer(many=True, allow_empty=False)

    def validate_items(self, items):
        ids = [item['producto'] for item in items]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError('Hay productos repetidos en la venta.')
        return items

    def create(self, validated_data):
        return registrar_venta(self.context['request'].user, validated_data['items'])

    def to_representation(self, instance):
        return VentaSerializer(instance).data
