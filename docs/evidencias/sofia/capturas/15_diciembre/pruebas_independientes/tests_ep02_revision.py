from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol, Usuario
from applications.solicitudes.models import Beneficiario, SolicitudAtencion


class EP02RevisionTests(TestCase):

    def test_creacion_y_visualizacion_desde_admin(self):
        admin = get_user_model().objects.create_superuser(
            username="revision_ep02",
            email="admin@example.com",
            password="Clave-Ficticia-2026!",
        )
        self.client.force_login(admin)

        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        solicitante = Usuario.objects.create(
            rol=rol,
            nombres="Solicitante",
            apellidos="Prueba",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo="solicitante@example.com",
            telefono="912345678",
            contrasena_hash=make_password("Clave-Ficticia-2026!"),
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        beneficiario = Beneficiario.objects.create(
            usuario=solicitante,
            nombres="Solicitante",
            apellidos="Prueba",
            rut=solicitante.rut,
            tipo_beneficiario="Titular",
            vinculo_funcionario="Titular",
        )

        area = AreaAtencion.objects.create(
            nombre_area="Area revision EP02",
            estado_area=True,
        )

        ruta = reverse("admin:solicitudes_solicitudatencion_add")
        self.assertEqual(self.client.get(ruta).status_code, 200)

        respuesta = self.client.post(
            ruta,
            {
                "solicitante": solicitante.pk,
                "beneficiario": beneficiario.pk,
                "area": area.pk,
                "motivo_consulta": "Motivo ficticio EP02",
                "antecedentes": "Datos de prueba",
                "fecha_hora_recepcion_0": "2026-12-15",
                "fecha_hora_recepcion_1": "12:00:00",
                "estado_actual": "recibida",
                "_save": "Guardar",
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        solicitud = SolicitudAtencion.objects.get(
            motivo_consulta="Motivo ficticio EP02"
        )

        self.assertEqual(solicitud.solicitante, solicitante)
        self.assertEqual(solicitud.beneficiario, beneficiario)
        self.assertEqual(solicitud.area, area)
        self.assertEqual(solicitud.estado_actual, "recibida")

        ruta_detalle = reverse(
            "admin:solicitudes_solicitudatencion_change",
            args=[solicitud.pk],
        )

        respuesta = self.client.get(ruta_detalle)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Motivo ficticio EP02")
