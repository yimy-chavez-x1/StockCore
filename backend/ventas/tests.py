# pruebas de ventas y dashboard

from datetime import timedelta
from threading import Barrier, Thread

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from productos.models import Categoria, Producto

from .models import Venta
from .services import registrar_venta

User = get_user_model()


def crear_producto(sku='A', precio=1000, stock=10, minimo=2):
    categoria, _ = Categoria.objects.get_or_create(nombre='General')
    return Producto.objects.create(
        nombre=f'Producto {sku}', sku=sku, precio=precio,
        stock_actual=stock, stock_minimo=minimo, categoria=categoria,
    )


class VentaTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana')
        self.beto = User.objects.create_user('beto')
        self.jefa = User.objects.create_superuser('jefa')
        self.a = crear_producto('A', precio=1000, stock=10)
        self.b = crear_producto('B', precio=500, stock=3)
        self.client.force_authenticate(self.ana)

    def vender(self, *pares, **extra):
        items = [{'producto': p.pk, 'cantidad': n, **extra} for p, n in pares]
        return self.client.post(reverse('venta-list'), {'items': items}, format='json')

    def test_vender_calcula_total_y_descuenta_stock(self):
        r = self.vender((self.a, 2), (self.b, 3))
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['total'], 3500)
        self.assertEqual(r.data['vendedor'], 'ana')
        self.a.refresh_from_db()
        self.b.refresh_from_db()
        self.assertEqual((self.a.stock_actual, self.b.stock_actual), (8, 0))

    def test_sin_stock_no_se_descuenta_nada(self):
        r = self.vender((self.a, 2), (self.b, 4))
        self.assertEqual(r.status_code, 400)
        self.assertIn('Producto B', r.data['detail'])
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock_actual, 10)
        self.assertEqual(Venta.objects.count(), 0)

    def test_ignora_el_precio_que_manda_el_cliente(self):
        self.assertEqual(self.vender((self.a, 1), precio_unitario=1).data['total'], 1000)

    def test_rechaza_items_invalidos(self):
        self.assertEqual(self.vender().status_code, 400)
        self.assertEqual(self.vender((self.a, 0)).status_code, 400)
        self.assertEqual(self.vender((self.a, -5)).status_code, 400)
        self.assertEqual(self.vender((self.a, 1), (self.a, 1)).status_code, 400)
        r = self.client.post(
            reverse('venta-list'), {'items': [{'producto': 99999, 'cantidad': 1}]}, format='json',
        )
        self.assertEqual(r.status_code, 400)

    def test_cambiar_el_precio_no_altera_ventas_pasadas(self):
        venta_id = self.vender((self.a, 1)).data['id']
        Producto.objects.filter(pk=self.a.pk).update(precio=9999)
        r = self.client.get(reverse('venta-detail', args=[venta_id]))
        self.assertEqual(r.data['detalles'][0]['subtotal'], 1000)

    def test_trabajador_ve_solo_sus_ventas_y_admin_todas(self):
        venta_id = self.vender((self.a, 1)).data['id']
        for user, visibles, estado in [(self.ana, 1, 200), (self.beto, 0, 404), (self.jefa, 1, 200)]:
            with self.subTest(user=user.username):
                self.client.force_authenticate(user)
                self.assertEqual(self.client.get(reverse('venta-list')).data['count'], visibles)
                detalle = self.client.get(reverse('venta-detail', args=[venta_id]))
                self.assertEqual(detalle.status_code, estado)

    def test_una_venta_no_se_edita_ni_se_borra(self):
        self.client.force_authenticate(self.jefa)
        url = reverse('venta-detail', args=[registrar_venta(self.ana, [
            {'producto': self.a.pk, 'cantidad': 1},
        ]).pk])
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.assertEqual(self.client.patch(url, {'total': 1}).status_code, 405)

    def test_no_borra_producto_vendido(self):
        self.vender((self.a, 1))
        self.client.force_authenticate(self.jefa)
        r = self.client.delete(reverse('producto-detail', args=[self.a.pk]))
        self.assertEqual(r.status_code, 400)
        self.assertTrue(Producto.objects.filter(pk=self.a.pk).exists())


class DashboardTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana')
        self.client.force_authenticate(User.objects.create_superuser('jefa'))

    def test_solo_admin(self):
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 403)

    def test_resumen(self):
        a, b = crear_producto('A', stock=10), crear_producto('B', precio=500, stock=3, minimo=2)
        registrar_venta(self.ana, [{'producto': a.pk, 'cantidad': 1}])
        registrar_venta(self.ana, [{'producto': b.pk, 'cantidad': 2}])
        antigua = registrar_venta(self.ana, [{'producto': a.pk, 'cantidad': 1}])
        Venta.objects.filter(pk=antigua.pk).update(fecha=timezone.now() - timedelta(days=60))

        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.data['hoy'], {'total': 2000, 'cantidad': 2})
        self.assertEqual(r.data['mes'], {'total': 2000, 'cantidad': 2})
        self.assertEqual(len(r.data['ultimos_7_dias']), 7)
        self.assertEqual([d['total'] for d in r.data['ultimos_7_dias']], [0] * 6 + [2000])
        self.assertEqual(
            [(p['nombre'], p['unidades']) for p in r.data['mas_vendidos']],
            [('Producto B', 2), ('Producto A', 1)],
        )
        self.assertEqual([p['sku'] for p in r.data['stock_bajo']], ['B'])

    def test_sin_ventas(self):
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.data['hoy'], {'total': 0, 'cantidad': 0})


class VentasSimultaneasTests(TransactionTestCase):
    """con TestCase normal los hilos no ven los datos"""

    def test_dos_personas_venden_la_ultima_unidad(self):
        ana = User.objects.create_user('ana')
        producto = crear_producto(stock=1)
        salida = Barrier(2)
        resultados = []

        def vender():
            try:
                salida.wait(timeout=10)  # para que partan juntos
                registrar_venta(ana, [{'producto': producto.pk, 'cantidad': 1}])
                resultados.append('vendida')
            except ValidationError:
                resultados.append('sin stock')
            finally:
                connection.close()

        hilos = [Thread(target=vender) for _ in range(2)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join()

        self.assertEqual(sorted(resultados), ['sin stock', 'vendida'])
        producto.refresh_from_db()
        self.assertEqual(producto.stock_actual, 0)
        self.assertEqual(Venta.objects.count(), 1)
