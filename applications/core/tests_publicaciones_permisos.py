from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.core.models import Publicacion


class PublicacionesPermisosTests(TestCase):
    def test_visitante_no_puede_ver_la_gestion(self):
        respuesta = self.client.get(reverse("core:gestionar_publicaciones"))
        self.assertEqual(respuesta.status_code, 302)

    def test_visitante_no_puede_crear_publicaciones(self):
        respuesta = self.client.post(reverse("core:crear_publicacion"), {})
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Publicacion.objects.count(), 0)

    def test_visitante_no_puede_editar_archivar_ni_eliminar(self):
        for nombre in ("core:editar_publicacion", "core:archivar_publicacion", "core:eliminar_publicacion"):
            respuesta = self.client.post(reverse(nombre, args=[1]), {})
            self.assertEqual(respuesta.status_code, 302, nombre)
            self.assertIn("login", respuesta["Location"], nombre)

    def test_usuario_sin_permisos_no_puede_ver_la_gestion(self):
        cuenta = get_user_model().objects.create_user(
            username="sin.permisos.pub@example.com",
            email="sin.permisos.pub@example.com",
            password="Clave-Ficticia-Pub-2026!",
        )
        self.client.force_login(cuenta)
        respuesta = self.client.get(reverse("core:gestionar_publicaciones"))
        self.assertEqual(respuesta.status_code, 302)

    def test_administrador_puede_ver_la_gestion(self):
        cuenta = get_user_model().objects.create_user(
            username="admin.pub@example.com",
            email="admin.pub@example.com",
            password="Clave-Ficticia-Pub-2026!",
            is_staff=True,
        )
        self.client.force_login(cuenta)
        respuesta = self.client.get(reverse("core:gestionar_publicaciones"))
        self.assertEqual(respuesta.status_code, 200)