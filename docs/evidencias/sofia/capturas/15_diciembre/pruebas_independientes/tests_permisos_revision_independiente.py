from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol, Usuario
from applications.voluntarios.models import (
    PostulacionVoluntario,
    EvaluacionPostulacion,
)


class VoluntariadoPermisosRevisionTests(TestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        correo = "solicitante.revision@example.com"
        clave = "Clave-Ficticia-2026!"

        Usuario.objects.create(
            rol=rol,
            nombres="Solicitante",
            apellidos="Prueba",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo=correo,
            telefono="912345678",
            contrasena_hash=make_password(clave),
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        cuenta = get_user_model().objects.create_user(
            username=correo,
            email=correo,
            password=clave,
        )

        self.client.force_login(cuenta)

        area = AreaAtencion.objects.create(
            nombre_area="Area revision",
            estado_area=True,
        )

        self.postulacion = PostulacionVoluntario.objects.create(
            nombres="Voluntario",
            apellidos="Ficticio",
            rut="12.345.678-5",
            correo="voluntario@example.com",
            telefono="912345679",
            area_interes=area,
            antecedentes_generales="Datos ficticios",
            motivacion="Prueba independiente",
        )

    def test_solicitante_no_consulta_postulaciones(self):
        respuesta = self.client.get(
            reverse("consultar_postulaciones")
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_solicitante_no_abre_evaluacion(self):
        respuesta = self.client.get(
            reverse("evaluar_postulacion", args=[self.postulacion.pk])
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_solicitante_no_aprueba_postulacion(self):
        respuesta = self.client.post(
            reverse("evaluar_postulacion", args=[self.postulacion.pk]),
            {
                "resultado": "aprobada",
                "observaciones": "Prueba de autorizacion",
            },
        )

        self.postulacion.refresh_from_db()

        self.assertEqual(
            self.postulacion.estado,
            PostulacionVoluntario.Estado.PENDIENTE,
        )
        self.assertFalse(
            EvaluacionPostulacion.objects.filter(
                postulacion=self.postulacion
            ).exists()
        )
        self.assertEqual(respuesta.status_code, 403)
