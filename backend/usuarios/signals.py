# cuando se crea un usuario se le crea su perfil solo

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Perfil


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, raw, **kwargs):
    """los que se crean con createsuperuser quedan como admin"""
    if created and not raw:  # con raw los perfiles ya vienen en los datos
        rol = Perfil.Rol.ADMIN if instance.is_superuser else Perfil.Rol.TRABAJADOR
        Perfil.objects.create(usuario=instance, rol=rol)
