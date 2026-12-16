import re
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from applications.usuarios.models import Rol, Usuario


@override_settings(
    MAILERS={
        "default": {
            "BACKEND": "django.core.mail.backends.locmem.EmailBackend",
        },
    },
    DEFAULT_FROM_EMAIL="fundacion@example.com",
)
class RecuperacionContrasenaTests(TestCase):

    def setUp(self):
        self.clave_original = "ClaveAnterior-2026!"
        self.clave_nueva = "NuevaClave-Segura-2026!"

        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.perfil = Usuario.objects.create(
            rol=rol,
            nombres="Usuario",
            apellidos="Prueba",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo="solicitante@example.com",
            telefono="912345678",
            contrasena_hash=make_password(self.clave_original),
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        self.cuenta = get_user_model().objects.create_user(
            username=self.perfil.correo,
            email=self.perfil.correo,
            password=self.clave_original,
            is_active=True,
        )

    def solicitar_recuperacion(self, correo):
        return self.client.post(
            reverse("solicitudes:password_reset"),
            {"email": correo},
        )

    def test_recuperacion_completa_sincroniza_contrasenas(self):
        respuesta = self.solicitar_recuperacion(self.perfil.correo)

        self.assertRedirects(
            respuesta,
            reverse("solicitudes:password_reset_done"),
        )

        self.assertEqual(len(mail.outbox), 1)

        mensaje = mail.outbox[0]

        self.assertEqual(mensaje.to, [self.perfil.correo])
        self.assertEqual(mensaje.from_email, "fundacion@example.com")
        self.assertNotIn(self.clave_original, mensaje.body)

        enlace = re.search(r"https?://[^\s]+", mensaje.body)
        self.assertIsNotNone(enlace)

        ruta = urlsplit(enlace.group()).path

        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 302)

        ruta_confirmacion = respuesta.url

        respuesta = self.client.get(ruta_confirmacion)
        self.assertEqual(respuesta.status_code, 200)

        respuesta = self.client.post(
            ruta_confirmacion,
            {
                "new_password1": self.clave_nueva,
                "new_password2": self.clave_nueva,
            },
        )

        self.assertRedirects(
            respuesta,
            reverse("solicitudes:password_reset_complete"),
        )

        self.cuenta.refresh_from_db()
        self.perfil.refresh_from_db()

        self.assertTrue(self.cuenta.check_password(self.clave_nueva))
        self.assertFalse(self.cuenta.check_password(self.clave_original))
        self.assertTrue(
            check_password(
                self.clave_nueva,
                self.perfil.contrasena_hash,
            )
        )
        self.assertEqual(
            self.perfil.contrasena_hash,
            self.cuenta.password,
        )

        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.context["validlink"])

    def test_correo_desconocido_no_envia_mensaje(self):
        respuesta = self.solicitar_recuperacion("noexiste@example.com")

        self.assertRedirects(
            respuesta,
            reverse("solicitudes:password_reset_done"),
        )

        self.assertEqual(len(mail.outbox), 0)

    def test_cuenta_inactiva_no_recibe_recuperacion(self):
        self.cuenta.is_active = False
        self.cuenta.save(update_fields=["is_active"])

        respuesta = self.solicitar_recuperacion(self.perfil.correo)

        self.assertRedirects(
            respuesta,
            reverse("solicitudes:password_reset_done"),
        )

        self.assertEqual(len(mail.outbox), 0)
