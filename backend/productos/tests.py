# pruebas de productos y stock

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Categoria, Producto

User = get_user_model()


class ProductoTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Bebidas')
        self.producto = Producto.objects.create(
            nombre='Agua 500 ml', sku='BEB-001', precio=900,
            stock_actual=10, stock_minimo=5, categoria=self.categoria,
        )

    def test_la_base_rechaza_stock_negativo(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Producto.objects.filter(pk=self.producto.pk).update(stock_actual=-1)

    def test_sku_es_unico(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Producto.objects.create(
                nombre='Otro', sku='BEB-001', precio=1, categoria=self.categoria,
            )

    def test_no_borra_categoria_con_productos(self):
        with self.assertRaises(ProtectedError):
            self.categoria.delete()

    def test_stock_bajo(self):
        self.assertFalse(self.producto.stock_bajo)
        self.producto.stock_actual = 5
        self.assertTrue(self.producto.stock_bajo)


class ProductoAPITests(APITestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Bebidas')
        self.producto = Producto.objects.create(
            nombre='Agua', sku='BEB-001', precio=900, stock_actual=10, categoria=self.categoria,
        )
        self.detalle = reverse('producto-detail', args=[self.producto.pk])
        self.ajuste = reverse('producto-ajustar-stock', args=[self.producto.pk])
        self.client.force_authenticate(User.objects.create_superuser('jefa'))

    def crear(self, **cambios):
        datos = {'nombre': 'Jugo', 'sku': 'BEB-002', 'precio': 1200, 'stock_actual': 5,
                 'categoria': self.categoria.pk}
        return self.client.post(reverse('producto-list'), {**datos, **cambios})

    def test_admin_crea_edita_y_borra(self):
        r = self.crear()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['stock_actual'], 5)
        self.assertEqual(self.client.patch(self.detalle, {'precio': 950}).data['precio'], 950)
        self.assertEqual(self.client.delete(self.detalle).status_code, 204)

    def test_rechaza_datos_invalidos(self):
        for campo, valor in [('sku', 'BEB-001'), ('precio', -1), ('nombre', ''), ('categoria', 999)]:
            with self.subTest(campo=campo):
                r = self.crear(**{campo: valor})
                self.assertEqual(r.status_code, 400)
                self.assertIn(campo, r.data)

    def test_trabajador_lee_pero_no_modifica(self):
        self.client.force_authenticate(User.objects.create_user('ana'))
        self.assertEqual(self.client.get(reverse('producto-list')).status_code, 200)
        self.assertEqual(self.crear().status_code, 403)
        self.assertEqual(self.client.patch(self.detalle, {'precio': 1}).status_code, 403)
        self.assertEqual(self.client.delete(self.detalle).status_code, 403)
        self.assertEqual(self.client.post(self.ajuste, {'cantidad': 5}).status_code, 403)
        self.assertEqual(self.client.post(reverse('categoria-list'), {'nombre': 'X'}).status_code, 403)

    def test_sin_sesion_no_entra(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(reverse('producto-list')).status_code, 401)

    def test_editar_no_pisa_el_stock(self):
        self.client.patch(self.detalle, {'precio': 950, 'stock_actual': 999})
        self.producto.refresh_from_db()
        self.assertEqual((self.producto.precio, self.producto.stock_actual), (950, 10))

    def test_ajustar_stock(self):
        self.assertEqual(self.client.post(self.ajuste, {'cantidad': 5}).data['stock_actual'], 15)
        self.assertEqual(self.client.post(self.ajuste, {'cantidad': -15}).data['stock_actual'], 0)
        for invalida in [-1, 0, 'x', 2_147_483_648]:
            with self.subTest(cantidad=invalida):
                r = self.client.post(self.ajuste, {'cantidad': invalida})
                self.assertEqual(r.status_code, 400)

    def test_no_borra_categoria_con_productos(self):
        r = self.client.delete(reverse('categoria-detail', args=[self.categoria.pk]))
        self.assertEqual(r.status_code, 400)
        self.assertIn('detail', r.data)
