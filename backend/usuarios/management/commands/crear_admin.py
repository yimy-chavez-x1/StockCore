# crea el primer admin con las variables ADMIN_USERNAME y ADMIN_PASSWORD
# en el plan gratis de render no hay consola para usar createsuperuser

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Crea el primer administrador si todavía no existe.'

    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Ya hay un administrador, no se cambió nada.')
            return

        username = os.getenv('ADMIN_USERNAME')
        password = os.getenv('ADMIN_PASSWORD')
        if not username or not password:
            raise CommandError('Faltan las variables ADMIN_USERNAME y ADMIN_PASSWORD.')

        try:
            validate_password(password, User(username=username))
        except ValidationError as error:
            raise CommandError('ADMIN_PASSWORD no sirve: ' + ' '.join(error.messages))
        User.objects.create_superuser(username, password=password)
        self.stdout.write('Administrador creado.')
