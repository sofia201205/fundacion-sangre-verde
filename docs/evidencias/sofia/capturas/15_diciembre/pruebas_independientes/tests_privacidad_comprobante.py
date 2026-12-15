from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol, Usuario
from .models import Solicitud


class PrivacidadComprobanteTests(TestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        area = AreaAtencion.objects.create(
            nombre_area="Psicologia",
            descripcion="Area de prueba",
            estado_area=True,
        )

        self.titular, self.auth_titular = self.crear_titular(
            rol, "titular", "11111111-1"
        )

        self.otro, self.auth_otro = self.crear_titular(
            rol, "otro", "22222222-2"
        )

        self.solicitud = Solicitud.objects.create(
            solicitante=self.titular,
            area=area,
            beneficiario="Beneficiario ficticio",
            motivo="Solicitud de prueba",
            estado=Solicitud.Estado.RECIBIDA,
        )

        self.url = reverse(
            "solicitudes:comprobante_solicitud",
            kwargs={"pk": self.solicitud.pk},
        )

    def crear_titular(self, rol, nombre, rut):
        correo = f"{nombre}@example.com"

        titular = Usuario.objects.create(
            rol=rol,
            nombres=nombre,
            apellidos="Prueba",
            rut=rut,
            ciudad_residencia="Coquimbo",
            correo=correo,
            telefono="912345678",
            contrasena_hash="hash",
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        auth = get_user_model().objects.create_user(
            username=nombre,
            email=correo,
            password="ClaveFicticia123",
        )

        return titular, auth

    def test_titular_puede_ver_su_comprobante(self):
        self.client.force_login(self.auth_titular)
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.context["solicitud"].pk,
            self.solicitud.pk,
        )

    def test_otro_titular_no_puede_ver_comprobante(self):
        self.client.force_login(self.auth_otro)
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 404)

    def test_usuario_sin_sesion_no_puede_ver_comprobante(self):
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 302)