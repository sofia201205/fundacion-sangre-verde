from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import Rol, Usuario


class PerfilUsuarioTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create(
            rol=Rol.objects.get(nombre_rol="Solicitante"),
            nombres="Persona",
            apellidos="Ficticia",
            rut="22222222-2",
            ciudad_residencia="Coquimbo",
            correo="perfil.ficticio@example.com",
            telefono="912345678",
            contrasena_hash="sin-uso",
            tipo_solicitante="Familiar",
        )
        self.cuenta = get_user_model().objects.create_user(
            username="perfil.ficticio@example.com",
            email="perfil.ficticio@example.com",
            password="Perfil-Ficticio-2026!",
        )

    def datos(self, **cambios):
        datos = {
            "nombres": "Persona",
            "apellidos": "Ficticia",
            "ciudad_residencia": "Coquimbo",
            "correo": "perfil.ficticio@example.com",
            "telefono": "912345678",
        }
        datos.update(cambios)
        return datos

    def test_sin_sesion_redirige_al_inicio_de_sesion(self):
        respuesta = self.client.get(reverse("usuarios:perfil_usuario"))
        self.assertEqual(respuesta.status_code, 302)

    def test_solicitante_ve_sus_datos(self):
        self.client.force_login(self.cuenta)
        respuesta = self.client.get(reverse("usuarios:perfil_usuario"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Persona")

    def test_telefono_invalido_no_se_guarda(self):
        self.client.force_login(self.cuenta)
        respuesta = self.client.post(
            reverse("usuarios:editar_perfil_usuario"), self.datos(telefono="abc")
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("telefono", respuesta.context["form"].errors)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.telefono, "912345678")

    def test_cambiar_correo_actualiza_la_cuenta(self):
        self.client.force_login(self.cuenta)
        respuesta = self.client.post(
            reverse("usuarios:editar_perfil_usuario"),
            self.datos(correo="nuevo.ficticio@example.com"),
        )
        self.assertRedirects(respuesta, reverse("usuarios:perfil_usuario"))
        self.cuenta.refresh_from_db()
        self.assertEqual(self.cuenta.email, "nuevo.ficticio@example.com")
        self.assertEqual(self.cuenta.username, "nuevo.ficticio@example.com")

    def test_correo_en_uso_es_rechazado(self):
        get_user_model().objects.create_user(
            username="ocupado@example.com",
            email="ocupado@example.com",
            password="Ocupado-Ficticio-2026!",
        )
        self.client.force_login(self.cuenta)
        respuesta = self.client.post(
            reverse("usuarios:editar_perfil_usuario"),
            self.datos(correo="ocupado@example.com"),
        )
        self.assertContains(respuesta, "Ya existe una cuenta con este correo")

    def test_inicio_muestra_mi_perfil(self):
        self.client.force_login(self.cuenta)
        respuesta = self.client.get("/")
        self.assertContains(respuesta, reverse("usuarios:perfil_usuario"))