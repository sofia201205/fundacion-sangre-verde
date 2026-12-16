from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import Usuario, Rol, AreaAtencion
from .models import Beneficiario, Solicitud


class RutTitularIntegracionTests(TestCase):

    def test_reutiliza_titular_con_rut_distinto_formato(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""}
        )

        titular = Usuario.objects.create(
            rol=rol,
            nombres="Carlos",
            apellidos="Prueba",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo="titular@example.com",
            telefono="912345678",
            contrasena_hash="hash",
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        beneficiario = Beneficiario.objects.create(
            usuario=titular,
            rut="11111111-1",
            nombres="Carlos",
            apellidos="Prueba",
            tipo_beneficiario="Funcionario",
            vinculo_funcionario="Titular",
        )

        area = AreaAtencion.objects.create(
            nombre_area="Psicologia",
            descripcion="Prueba",
            estado_area=True,
        )

        auth = get_user_model().objects.create_user(
            username="titular_prueba",
            email=titular.correo,
            password="Prueba12345",
        )

        self.client.force_login(auth)

        respuesta = self.client.post(
            reverse("solicitudes:nueva_solicitud"),
            {
                "area": area.pk,
                "motivo": "Solicitud de prueba",
                "antecedentes": "",
                "tipo_beneficiario": "titular",
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        ruts = list(
            Beneficiario.objects.filter(usuario=titular)
            .values_list("rut", flat=True)
        )

        self.assertEqual(len(ruts), 1, f"RUT registrados: {ruts}")

        solicitud = Solicitud.objects.get(solicitante=titular)
        self.assertEqual(
            solicitud.beneficiario_registrado_id,
            beneficiario.pk,
        )
