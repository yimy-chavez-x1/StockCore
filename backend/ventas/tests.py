# pruebas de ventas y dashboard

from datetime import timedelta
from io import StringIO
from threading import Barrier, Thread

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from productos.models import Categoria, Producto

from .models import Venta
from .services import anular_venta, registrar_venta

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


class AnularVentaTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana')
        self.jefa = User.objects.create_superuser('jefa')
        self.a = crear_producto('A', precio=1000, stock=10)
        self.b = crear_producto('B', precio=500, stock=3)
        self.venta = registrar_venta(self.ana, [
            {'producto': self.a.pk, 'cantidad': 2}, {'producto': self.b.pk, 'cantidad': 3},
        ])
        self.client.force_authenticate(self.jefa)

    def anular(self, pk=None):
        return self.client.post(reverse('venta-anular', args=[pk or self.venta.pk]))

    def stocks(self):
        self.a.refresh_from_db()
        self.b.refresh_from_db()
        return self.a.stock_actual, self.b.stock_actual

    def test_anular_devuelve_el_stock_y_guarda_quien_fue(self):
        self.assertEqual(self.stocks(), (8, 0))
        r = self.anular()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['anulada_por'], 'jefa')
        self.assertIsNotNone(r.data['anulada_en'])
        self.assertEqual(self.stocks(), (10, 3))

    def test_la_venta_anulada_sigue_en_el_historial(self):
        self.anular()
        ventas = self.client.get(reverse('venta-list')).data['results']
        self.assertEqual([(v['id'], v['total']) for v in ventas], [(self.venta.pk, 3500)])

    def test_anular_dos_veces_no_devuelve_stock_de_nuevo(self):
        self.anular()
        r = self.anular()
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.stocks(), (10, 3))

    def test_el_trabajador_no_puede_anular_ni_sus_ventas(self):
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.anular().status_code, 403)
        self.assertEqual(self.stocks(), (8, 0))

    def test_sin_token_no_se_puede_anular(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.anular().status_code, 401)
        self.assertEqual(self.stocks(), (8, 0))

    def test_venta_que_no_existe(self):
        self.assertEqual(self.anular(pk=999999).status_code, 404)

    def test_una_venta_normal_no_figura_anulada(self):
        r = self.client.get(reverse('venta-detail', args=[self.venta.pk]))
        self.assertIsNone(r.data['anulada_en'])
        self.assertIsNone(r.data['anulada_por'])

    def test_el_dashboard_no_cuenta_las_anuladas(self):
        registrar_venta(self.ana, [{'producto': self.a.pk, 'cantidad': 1}])
        self.anular()
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.data['hoy'], {'total': 1000, 'cantidad': 1})
        self.assertEqual(r.data['mes'], {'total': 1000, 'cantidad': 1})
        self.assertEqual(r.data['ultimos_7_dias'][-1]['total'], 1000)
        self.assertEqual(
            [(p['nombre'], p['unidades']) for p in r.data['mas_vendidos']], [('Producto A', 1)],
        )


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

    def test_dos_personas_anulan_la_misma_venta(self):
        jefa = User.objects.create_superuser('jefa')
        producto = crear_producto(stock=5)
        venta = registrar_venta(jefa, [{'producto': producto.pk, 'cantidad': 2}])
        salida = Barrier(2)
        resultados = []

        def anular():
            try:
                salida.wait(timeout=10)
                anular_venta(venta.pk, jefa)
                resultados.append('anulada')
            except ValidationError:
                resultados.append('ya estaba')
            finally:
                connection.close()

        hilos = [Thread(target=anular) for _ in range(2)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join()

        self.assertEqual(sorted(resultados), ['anulada', 'ya estaba'])
        producto.refresh_from_db()
        self.assertEqual(producto.stock_actual, 5)


class CrearDemoTests(APITestCase):
    def crear(self):
        call_command('crear_demo', stdout=StringIO())

    def test_el_usuario_demo_entra_y_no_es_admin(self):
        self.crear()
        datos = {'username': 'demo', 'password': 'stockcore-demo'}
        r = self.client.post(reverse('login'), datos, format='json')
        self.assertEqual(r.status_code, 200)
        demo = User.objects.get(username='demo')
        self.assertEqual(demo.perfil.rol, 'trabajador')
        self.assertFalse(demo.is_staff)

    def test_repone_el_stock_sin_repetir_ni_cambiar_precios(self):
        self.crear()
        cantidad = Producto.objects.count()
        agua = Producto.objects.filter(sku='DEMO-001')
        agua.update(stock_actual=0, precio=1500)
        self.crear()
        self.assertEqual(Producto.objects.count(), cantidad)
        self.assertEqual(agua.get().stock_actual, 80)
        self.assertEqual(agua.get().precio, 1500)
