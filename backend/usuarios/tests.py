# pruebas de registro, login y roles

import os
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIRequestFactory, APITestCase

from .models import Perfil
from .permissions import EsAdmin

User = get_user_model()
CLAVE = 'Bodega-Sur-4821'


class PerfilTests(TestCase):
    def test_usuario_normal_nace_trabajador(self):
        user = User.objects.create_user('ana', password=CLAVE)
        self.assertEqual(user.perfil.rol, Perfil.Rol.TRABAJADOR)

    def test_superusuario_nace_admin(self):
        user = User.objects.create_superuser('jefa', password=CLAVE)
        self.assertEqual(user.perfil.rol, Perfil.Rol.ADMIN)

    def test_guardar_de_nuevo_no_cambia_el_rol(self):
        user = User.objects.create_user('ana', password=CLAVE)
        Perfil.objects.filter(usuario=user).update(rol=Perfil.Rol.ADMIN)
        user.save()
        self.assertEqual(Perfil.objects.get(usuario=user).rol, Perfil.Rol.ADMIN)


class RegistroTests(APITestCase):
    def setUp(self):
        self.jefa = User.objects.create_superuser('jefa', password=CLAVE)
        self.client.force_authenticate(self.jefa)

    def registrar(self, **cambios):
        datos = {'username': 'ana', 'email': 'ana@example.com', 'password': CLAVE}
        return self.client.post(reverse('register'), {**datos, **cambios})

    def test_registro_correcto(self):
        r = self.registrar()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['rol'], 'trabajador')
        self.assertNotIn('password', r.data)
        self.assertTrue(User.objects.get(username='ana').check_password(CLAVE))

    def test_solo_el_admin_registra(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.registrar().status_code, 401)
        self.client.force_authenticate(User.objects.create_user('luis', password=CLAVE))
        self.assertEqual(self.registrar().status_code, 403)
        self.assertFalse(User.objects.filter(username='ana').exists())

    def test_la_cuenta_nueva_siempre_es_trabajador(self):
        r = self.registrar(rol='admin', is_superuser=True, is_staff=True)
        self.assertEqual(r.status_code, 201)
        user = User.objects.get(username='ana')
        self.assertEqual(user.perfil.rol, Perfil.Rol.TRABAJADOR)
        self.assertFalse(user.is_superuser or user.is_staff)

    def test_rechaza_datos_invalidos(self):
        self.registrar()
        casos = [
            ('username', {'email': 'otra@example.com'}),
            ('email', {'username': 'otra', 'email': 'ANA@example.com'}),
            ('password', {'username': 'otra', 'email': 'o@example.com', 'password': '12345'}),
            ('email', {'username': 'otra', 'email': ''}),
        ]
        for campo, cambios in casos:
            with self.subTest(campo=campo, cambios=cambios):
                r = self.registrar(**cambios)
                self.assertEqual(r.status_code, 400)
                self.assertIn(campo, r.data)
        self.assertEqual(User.objects.count(), 2)  # la jefa y ana


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', 'ana@example.com', CLAVE)

    def login(self, password=CLAVE):
        return self.client.post(reverse('login'), {'username': 'ana', 'password': password})

    def test_login_devuelve_tokens_y_rol(self):
        r = self.login()
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.data)
        self.assertIn('refresh', r.data)
        self.assertEqual(r.data['usuario']['rol'], 'trabajador')

    def test_clave_incorrecta(self):
        r = self.login('incorrecta')
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.data['detail'], 'Usuario o contraseña incorrectos.')

    def test_usuario_inactivo_no_entra(self):
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.login().status_code, 401)

    def test_me_exige_token(self):
        self.assertEqual(self.client.get(reverse('me')).status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.login().data['access']}")
        r = self.client.get(reverse('me'))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['username'], 'ana')

    def test_refresh_entrega_nuevo_access(self):
        r = self.client.post(reverse('refresh'), {'refresh': self.login().data['refresh']})
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.data)


class EsAdminTests(TestCase):
    def permitido(self, user):
        request = APIRequestFactory().get('/')
        request.user = user
        return EsAdmin().has_permission(request, None)

    def test_solo_admin_pasa(self):
        self.assertTrue(self.permitido(User.objects.create_superuser('jefa', password=CLAVE)))
        self.assertFalse(self.permitido(User.objects.create_user('ana', password=CLAVE)))


class AdminDjangoTests(TestCase):
    def test_crear_usuario_desde_el_panel(self):
        self.client.force_login(User.objects.create_superuser('jefa', password=CLAVE))
        r = self.client.post(reverse('admin:auth_user_add'), {
            'username': 'ana', 'password1': CLAVE, 'password2': CLAVE,
            'usable_password': 'true',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(User.objects.get(username='ana').perfil.rol, Perfil.Rol.TRABAJADOR)


class GestionUsuariosTests(APITestCase):
    def setUp(self):
        self.jefa = User.objects.create_superuser('jefa', password=CLAVE)
        self.ana = User.objects.create_user('ana', password=CLAVE)
        self.client.force_authenticate(self.jefa)

    def cambiar(self, user, **datos):
        return self.client.patch(reverse('usuario-detail', args=[user.pk]), datos)

    def test_admin_lista_cambia_rol_y_desactiva(self):
        self.assertEqual(len(self.client.get(reverse('usuario-list')).data), 2)
        self.assertEqual(self.cambiar(self.ana, rol='admin').data['rol'], 'admin')
        self.assertFalse(self.cambiar(self.ana, is_active=False).data['is_active'])
        ana = User.objects.get(pk=self.ana.pk)
        self.assertEqual((ana.perfil.rol, ana.is_active), ('admin', False))

    def test_rechaza_rol_desconocido(self):
        self.assertEqual(self.cambiar(self.ana, rol='dios').status_code, 400)

    def test_admin_no_se_bloquea_a_si_mismo(self):
        self.assertEqual(self.cambiar(self.jefa, rol='trabajador').status_code, 400)
        self.assertEqual(self.cambiar(self.jefa, is_active=False).status_code, 400)

    def test_trabajador_no_entra(self):
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.get(reverse('usuario-list')).status_code, 403)
        self.assertEqual(self.cambiar(self.ana, rol='admin').status_code, 403)


class CrearAdminTests(APITestCase):
    def crear(self, **variables):
        with patch.dict(os.environ, variables):
            call_command('crear_admin', stdout=StringIO())

    def test_crea_un_admin_una_sola_vez(self):
        self.crear(ADMIN_USERNAME='jefa', ADMIN_PASSWORD='una-clave-larga-1')
        self.crear(ADMIN_USERNAME='jefa', ADMIN_PASSWORD='otra-clave-larga-2')
        jefa = get_user_model().objects.get()
        self.assertEqual(jefa.perfil.rol, 'admin')
        self.assertTrue(jefa.check_password('una-clave-larga-1'))

    def test_rechaza_una_clave_debil_o_vacia(self):
        for clave in ('1234', ''):
            with self.assertRaises(CommandError):
                self.crear(ADMIN_USERNAME='jefa', ADMIN_PASSWORD=clave)
        self.assertEqual(get_user_model().objects.count(), 0)
