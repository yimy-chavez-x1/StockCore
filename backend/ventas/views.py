# ventas y datos del dashboard

from datetime import timedelta

from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from productos.models import Producto
from productos.serializers import ProductoSerializer
from usuarios.models import Perfil
from usuarios.permissions import EsAdmin

from .models import DetalleVenta, Venta
from .serializers import CrearVentaSerializer, VentaSerializer
from .services import anular_venta


class PaginacionVentas(PageNumberPagination):
    page_size = 20


# las ventas no se editan ni se borran, solo se anulan
class VentaViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    pagination_class = PaginacionVentas

    def get_serializer_class(self):
        return CrearVentaSerializer if self.action == 'create' else VentaSerializer

    def get_queryset(self):
        ventas = Venta.objects.select_related(
            'vendedor', 'anulada_por',
        ).prefetch_related('detalles__producto')
        # El trabajador solo ve lo suyo; pedir una venta ajena le da error.
        if self.request.user.perfil.rol != Perfil.Rol.ADMIN:
            ventas = ventas.filter(vendedor=self.request.user)
        return ventas

    @action(detail=True, methods=['post'], permission_classes=[EsAdmin])
    def anular(self, request, pk=None):
        anular_venta(self.get_object().pk, request.user)
        return Response(VentaSerializer(self.get_object()).data)


def resumir(ventas):
    datos = ventas.aggregate(total=Sum('total'), cantidad=Count('id'))
    return {'total': datos['total'] or 0, 'cantidad': datos['cantidad']}


class DashboardView(APIView):
    permission_classes = [EsAdmin]

    def get(self, request):
        hoy = timezone.localdate()  # fecha de Chile
        hace_una_semana = hoy - timedelta(days=6)
        validas = Venta.objects.filter(anulada_en__isnull=True)  # las anuladas no suman

        por_dia = dict(
            validas.filter(fecha__date__gte=hace_una_semana)
            .annotate(dia=TruncDate('fecha'))
            .values('dia')
            .annotate(suma=Sum('total'))
            .order_by('dia')
            .values_list('dia', 'suma')
        )
        dias = [hace_una_semana + timedelta(days=n) for n in range(7)]

        mas_vendidos = (
            DetalleVenta.objects.filter(
                venta__fecha__date__gte=hoy.replace(day=1), venta__anulada_en__isnull=True,
            )
            .values('producto', nombre=F('producto__nombre'))
            .annotate(unidades=Sum('cantidad'))
            .order_by('-unidades', 'nombre')[:5]
        )
        stock_bajo = Producto.objects.select_related('categoria').filter(
            stock_actual__lte=F('stock_minimo'),
        ).order_by('stock_actual', 'nombre')

        return Response({
            'hoy': resumir(validas.filter(fecha__date=hoy)),
            'mes': resumir(validas.filter(fecha__date__gte=hoy.replace(day=1))),
            # los dias sin ventas van con 0
            'ultimos_7_dias': [{'dia': d, 'total': por_dia.get(d, 0)} for d in dias],
            'mas_vendidos': list(mas_vendidos),
            'stock_bajo': ProductoSerializer(stock_bajo, many=True).data,
        })
