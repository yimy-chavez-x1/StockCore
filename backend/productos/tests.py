from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from .models import Categoria, Producto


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
