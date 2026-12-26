# aparte de urls.py porque estas no llevan /auth/

from rest_framework.routers import SimpleRouter

from .views import GestionUsuarioViewSet

router = SimpleRouter()
router.register('usuarios', GestionUsuarioViewSet, basename='usuario')

urlpatterns = router.urls
