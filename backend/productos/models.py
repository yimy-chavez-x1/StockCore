from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)

    class Meta:
        verbose_name = 'categoría'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=150)
    sku = models.CharField('código/SKU', max_length=50, unique=True)
    descripcion = models.TextField('descripción', blank=True)
    # Pesos chilenos: sin decimales, por eso es entero.
    precio = models.PositiveIntegerField()
    # PositiveIntegerField crea un CHECK (>= 0) en PostgreSQL: la base misma
    # impide que el stock quede negativo.
    stock_actual = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField('stock mínimo', default=0)
    # PROTECT: no se puede borrar una categoría que todavía tiene productos.
    categoria = models.ForeignKey(
        Categoria,
        verbose_name='categoría',
        on_delete=models.PROTECT,
        related_name='productos',
    )

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} ({self.sku})'

    @property
    def stock_bajo(self):
        return self.stock_actual <= self.stock_minimo
