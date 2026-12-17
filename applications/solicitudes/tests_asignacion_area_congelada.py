from django.contrib.auth.models import User
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol
from applications.usuarios.views import _sincronizar_rol
from applications.voluntarios.models import Profesional

from .models import (
    AsignacionProfesional,
    AsignacionSolicitud,
    SolicitudAtencion,
)
from .tests_reserva import ReservaBase, crear_usuario


class AsignacionAreaCongeladaTests(ReservaBase):

    def setUp(self):
        super().setUp()

        self.rol_coord = Rol.objects.create(
            nombre_rol="Coordinador de área",
            descripcion="",
        )

        self.usuario_coord = crear_usuario(
            self.rol_coord,
            5,
            "coord@example.com",
        )

        self.coordinador = User.objects.create_user(
            username="coord",
            email="coord@example.com",
            password="pass12345",
        )

        _sincronizar_rol(
            self.usuario_coord,
            self.coordinador,
            self.area,
        )

        self.client.force_login(self.coordinador)

        self.perfil_profesional = Profesional.objects.create(
            usuario=self.profesional,
            area=self.area,
            activo=True,
        )

        self.solicitud.beneficiario_registrado = (
            self.beneficiario
        )

        self.solicitud.save(
            update_fields=["beneficiario_registrado"]
        )

        self.url_asignar = reverse(
            "solicitudes:asignar_profesional",
            args=[self.solicitud.pk],
        )

        self.url_detalle = reverse(
            "solicitudes:solicitud_detalle",
            args=[self.solicitud.pk],
        )

        self.area.estado_area = False
        self.area.save(update_fields=["estado_area"])

    def test_asignar_solicitud_anterior_area_congelada(self):
        respuesta = self.client.post(
            self.url_asignar,
            {
                "profesional": self.perfil_profesional.pk,
            },
        )

        self.assertRedirects(
            respuesta,
            self.url_detalle,
            fetch_redirect_response=False,
        )

        asignacion = AsignacionSolicitud.objects.get(
            solicitud=self.solicitud
        )

        self.assertEqual(
            asignacion.profesional,
            self.perfil_profesional,
        )

        solicitud_atencion = SolicitudAtencion.objects.get(
            solicitud_origen=self.solicitud
        )

        self.assertTrue(
            AsignacionProfesional.objects.filter(
                solicitud=solicitud_atencion,
                profesional=self.profesional,
                estado_asignacion="Asignada",
            ).exists()
        )

        self.area.refresh_from_db()
        self.assertFalse(self.area.estado_area)

    def test_rechaza_profesional_inactivo(self):
        self.perfil_profesional.activo = False

        self.perfil_profesional.save(
            update_fields=["activo"]
        )

        respuesta = self.client.post(
            self.url_asignar,
            {
                "profesional": self.perfil_profesional.pk,
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            AsignacionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).exists()
        )

    def test_rechaza_profesional_de_otra_area(self):
        otra_area = AreaAtencion.objects.create(
            nombre_area="Jurídica",
            descripcion="",
            estado_area=True,
        )

        self.perfil_profesional.area = otra_area

        self.perfil_profesional.save(
            update_fields=["area"]
        )

        respuesta = self.client.post(
            self.url_asignar,
            {
                "profesional": self.perfil_profesional.pk,
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            AsignacionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).exists()
        )

    def test_rechaza_profesional_con_cuenta_inactiva(self):
        self.profesional.estado_cuenta = False

        self.profesional.save(
            update_fields=["estado_cuenta"]
        )

        respuesta = self.client.post(
            self.url_asignar,
            {
                "profesional": self.perfil_profesional.pk,
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            AsignacionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).exists()
        )