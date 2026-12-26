# registro, login y manejo de usuarios

from django.contrib.auth import get_user_model
from rest_framework import generics, mixins, viewsets
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import EsAdmin
from .serializers import (
    GestionUsuarioSerializer,
    LoginSerializer,
    RegistroSerializer,
    UsuarioSerializer,
)


# solo el admin puede crear cuentas
class RegistroView(generics.CreateAPIView):
    serializer_class = RegistroSerializer
    permission_classes = [EsAdmin]


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class MiUsuarioView(generics.RetrieveAPIView):
    serializer_class = UsuarioSerializer

    def get_object(self):
        return self.request.user


class GestionUsuarioViewSet(
    mixins.ListModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet,
):
    """los usuarios no se borran, se desactivan para no perder sus ventas"""

    queryset = get_user_model().objects.select_related('perfil').order_by('username')
    serializer_class = GestionUsuarioSerializer
    permission_classes = [EsAdmin]
    http_method_names = ['get', 'patch', 'head', 'options']
