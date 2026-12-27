# aca se hace la venta, revisa el stock, guarda y descuenta. tambien se anula

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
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


@transaction.atomic
def anular_venta(venta_id, usuario):
    """marca la venta como anulada y devuelve el stock"""
    # bloquea la venta, asi dos personas no la anulan a la vez y el stock no vuelve doble
    venta = get_object_or_404(Venta.objects.select_for_update(), pk=venta_id)
    if venta.anulada_en:
        raise ValidationError({'detail': 'Esta venta ya está anulada.'})

    cantidades = dict(venta.detalles.values_list('producto_id', 'cantidad'))
    # mismo orden que al vender, para que no se traben entre ellas
    productos = Producto.objects.select_for_update().filter(pk__in=cantidades).order_by('pk')
    for producto in productos:
        producto.stock_actual += cantidades[producto.pk]
        producto.save(update_fields=['stock_actual'])

    venta.anulada_en = timezone.now()
    venta.anulada_por = usuario
    venta.save(update_fields=['anulada_en', 'anulada_por'])
    return venta
