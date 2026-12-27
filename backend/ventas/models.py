# venta es la boleta y detalle es cada linea de la boleta

from django.conf import settings
from django.db import models

from productos.models import Producto


class Venta(models.Model):
    # borrar un usuario no puede borrar el historial de ventas.
    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='ventas',
    )
    fecha = models.DateTimeField(auto_now_add=True, db_index=True)
    total = models.PositiveBigIntegerField()

    # si estan vacios la venta es valida. no se borra para no perder el historial
    anulada_en = models.DateTimeField(null=True, blank=True)
    anulada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        null=True, blank=True, related_name='ventas_anuladas',
    )

    class Meta:
        ordering = ['-fecha', '-id']

    def __str__(self):
        return f'Venta {self.pk} (${self.total})'


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='detalles')
    cantidad = models.PositiveIntegerField()
    # Copia del precio al momento de vender, si mañana sube, esta venta no cambia.
    precio_unitario = models.PositiveIntegerField()

    class Meta:
        verbose_name_plural = 'detalles de venta'

    def __str__(self):
        return f'{self.cantidad} x {self.producto}'

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario
