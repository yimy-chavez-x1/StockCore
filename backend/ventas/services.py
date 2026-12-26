# aca se hace la venta, revisa el stock, guarda y descuenta

from django.db import transaction
from rest_framework.exceptions import ValidationError

from productos.models import Producto

from .models import DetalleVenta, Venta


@transaction.atomic
def registrar_venta(vendedor, items):
    """si algo falla no se guarda nada"""
    cantidades = {item['producto']: item['cantidad'] for item in items}

    # bloquea los productos hasta terminar, asi dos personas no venden la misma
    # ultima unidad. van ordenados por id para que dos ventas no se traben entre ellas
    productos = list(
        Producto.objects.select_for_update().filter(pk__in=cantidades).order_by('pk')
    )

    errores = []
    if len(productos) < len(cantidades):
        errores.append('Uno de los productos ya no existe.')
    for producto in productos:
        if producto.stock_actual < cantidades[producto.pk]:
            errores.append(f'{producto.nombre}: quedan {producto.stock_actual} unidades.')
    if errores:
        raise ValidationError({'detail': ' '.join(errores)})

    # el precio se saca de la base, no de lo que mande el navegador
    venta = Venta.objects.create(
        vendedor=vendedor,
        total=sum(p.precio * cantidades[p.pk] for p in productos),
    )
    DetalleVenta.objects.bulk_create(
        DetalleVenta(
            venta=venta, producto=p, cantidad=cantidades[p.pk], precio_unitario=p.precio,
        )
        for p in productos
    )
    for producto in productos:
        producto.stock_actual -= cantidades[producto.pk]
        producto.save(update_fields=['stock_actual'])

    return venta
