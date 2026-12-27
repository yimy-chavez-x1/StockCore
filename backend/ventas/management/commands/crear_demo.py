# usuario y productos para que cualquiera pueda probar la app publicada
# se puede correr muchas veces, no repite nada y vuelve a llenar el stock

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from productos.models import Categoria, Producto

# la clave es publica a proposito, este usuario es trabajador y solo puede vender
USUARIO = 'demo'
CLAVE = 'stockcore-demo'

# nombre, sku, precio, stock, stock minimo, categoria
PRODUCTOS = [
    ('Agua mineral 500 ml', 'DEMO-001', 900, 80, 15, 'Bebidas'),
    ('Jugo de naranja 1 L', 'DEMO-002', 1890, 40, 10, 'Bebidas'),
    ('Café molido 250 g', 'DEMO-003', 4990, 25, 5, 'Almacén'),
    ('Arroz 1 kg', 'DEMO-004', 1590, 60, 12, 'Almacén'),
    ('Galletas de avena', 'DEMO-005', 1290, 6, 10, 'Snacks'),  # parte con stock bajo
    ('Papas fritas 200 g', 'DEMO-006', 2190, 35, 8, 'Snacks'),
]


class Command(BaseCommand):
    help = 'Crea el usuario y los productos de prueba, y repone su stock.'

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        if not User.objects.filter(username=USUARIO).exists():
            User.objects.create_user(USUARIO, password=CLAVE)

        for nombre, sku, precio, stock, minimo, nombre_categoria in PRODUCTOS:
            categoria, _ = Categoria.objects.get_or_create(nombre=nombre_categoria)
            Producto.objects.get_or_create(sku=sku, defaults={
                'nombre': nombre, 'precio': precio, 'stock_actual': stock,
                'stock_minimo': minimo, 'categoria': categoria,
            })
            # solo sube el stock si bajo, no toca precios ni nombres
            Producto.objects.filter(sku=sku, stock_actual__lt=stock).update(stock_actual=stock)

        self.stdout.write('Datos de prueba listos.')
