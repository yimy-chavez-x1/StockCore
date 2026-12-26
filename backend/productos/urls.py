from rest_framework.routers import SimpleRouter

from .views import CategoriaViewSet, ProductoViewSet


router = SimpleRouter()
router.register('categorias', CategoriaViewSet, basename='categoria')
router.register('productos', ProductoViewSet, basename='producto')

urlpatterns = router.urls
