# perfil guarda el rol, lo demas (nombre, correo, clave) ya viene en el User de django

from django.conf import settings
from django.db import models


class Perfil(models.Model):
    class Rol(models.TextChoices):
        ADMIN = 'admin', 'Administrador'
        TRABAJADOR = 'trabajador', 'Trabajador'

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil',
    )
    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.TRABAJADOR)

    class Meta:
        verbose_name_plural = 'perfiles'

    def __str__(self):
        return f'{self.usuario} ({self.get_rol_display()})'
