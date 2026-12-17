from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.core.models import InformacionInstitucional


class EditarInformacionInstitucionalPermisosTests(TestCase):
    def setUp(self):
        self.url = reverse("core:editar_informacion_institucional")

    def test_visitante_no_puede_abrir_el_formulario(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 302)

    def test_visitante_no_puede_modificar_la_informacion(self):
        self.client.post(self.url, {"mision": "Texto no autorizado"})
        self.assertFalse(
            InformacionInstitucional.objects.filter(mision="Texto no autorizado").exists()
        )

    def test_usuario_sin_permisos_no_puede_abrir_el_formulario(self):
        cuenta = get_user_model().objects.create_user(
            username="sin.permisos@example.com",
            email="sin.permisos@example.com",
            password="Clave-Ficticia-Info-2026!",
        )
        self.client.force_login(cuenta)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 302)

    def test_administrador_puede_abrir_el_formulario(self):
        cuenta = get_user_model().objects.create_user(
            username="admin.info@example.com",
            email="admin.info@example.com",
            password="Clave-Ficticia-Info-2026!",
            is_staff=True,
        )
        self.client.force_login(cuenta)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)