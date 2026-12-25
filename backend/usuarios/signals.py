from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Perfil


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, raw, **kwargs):
    """Todo usuario nuevo recibe un perfil; los de createsuperuser nacen admin."""
    if created and not raw:  # raw: loaddata ya trae sus propios perfiles
        rol = Perfil.Rol.ADMIN if instance.is_superuser else Perfil.Rol.TRABAJADOR
        Perfil.objects.create(usuario=instance, rol=rol)
