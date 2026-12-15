from datetime import time

from django.contrib.auth.models import User
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol
from applications.usuarios.views import _sincronizar_rol

from .models import Atencion
from .tests_reserva import ReservaBase, crear_usuario
from .tests_navegacion import BaseNavegacion


class ReservaAreaCongeladaTests(ReservaBase):

    def congelar_area(self):
        self.area.estado_area = False
        self.area.save(update_fields=["estado_area"])

    def test_congelar_conserva_asignacion_anterior(self):
        self.asignar()

        self.congelar_area()

        self.sa.refresh_from_db()
        self.solicitud.refresh_from_db()

        self.assertEqual(
            self.sa.solicitud_origen_id,
            self.solicitud.pk,
        )

        self.assertEqual(
            self.solicitud.estado,
            "aprobada",
        )

        self.assertEqual(
            self.solicitud.area_id,
            self.area.pk,
        )

    def test_congelar_conserva_hora_agendada(self):
        self.asignar()

        cita = self.atencion(hora=time(11))

        fecha_original = cita.fecha_atencion
        hora_original = cita.hora_atencion

        self.congelar_area()

        cita.refresh_from_db()

        self.assertTrue(cita.activa)
        self.assertEqual(
            cita.fecha_atencion,
            fecha_original,
        )
        self.assertEqual(
            cita.hora_atencion,
            hora_original,
        )
        self.assertEqual(
            cita.profesional_id,
            self.profesional.pk,
        )

    def test_solicitud_anterior_permite_reservar(self):
        self.asignar()
        self.congelar_area()

        respuesta = self.client.post(
            self.url,
            {
                "fecha": "2026-12-14",
                "hora": "11:00",
            },
        )

        self.assertRedirects(
            respuesta,
            self.url,
            fetch_redirect_response=False,
        )

        self.assertTrue(
            Atencion.objects.filter(
                solicitud=self.sa,
                profesional=self.profesional,
                activa=True,
                hora_atencion=time(11),
            ).exists()
        )

    def test_sin_asignacion_sigue_sin_poder_reservar(self):
        self.congelar_area()

        respuesta = self.client.get(self.url)

        self.assertContains(
            respuesta,
            "Aún no puedes reservar",
        )

        self.assertNotContains(
            respuesta,
            "Confirmar reserva",
        )

    def test_reactivar_conserva_cita_existente(self):
        self.asignar()
        cita = self.atencion(hora=time(11))

        self.congelar_area()

        self.area.estado_area = True
        self.area.save(update_fields=["estado_area"])

        cita.refresh_from_db()

        self.assertTrue(cita.activa)
        self.assertEqual(cita.hora_atencion, time(11))
        self.assertEqual(
            Atencion.objects.filter(
                solicitud=self.sa
            ).count(),
            1,
        )


class CoordinadorAreaCongeladaTests(ReservaBase):

    def setUp(self):
        super().setUp()

        self.rol_coord = Rol.objects.create(
            nombre_rol="Coordinador de área",
            descripcion="",
        )

        self.coordinador = self.crear_coordinador(
            5,
            "coord@example.com",
            self.area,
            "coord",
        )

        self.url_lista = reverse(
            "solicitudes:coordinador_lista"
        )

        self.url_detalle = reverse(
            "solicitudes:solicitud_detalle",
            args=[self.solicitud.pk],
        )

        self.client.force_login(self.coordinador)

    def crear_coordinador(self, n, correo, area, username):
        usuario = crear_usuario(
            self.rol_coord,
            n,
            correo,
        )

        cuenta = User.objects.create_user(
            username=username,
            email=correo,
            password="pass12345",
        )

        _sincronizar_rol(usuario, cuenta, area)

        return cuenta

    def congelar_area(self):
        self.area.estado_area = False
        self.area.save(update_fields=["estado_area"])

    def test_coordinador_visualiza_cita_anterior(self):
        self.asignar()
        self.atencion(hora=time(11))

        self.congelar_area()

        respuesta = self.client.get(self.url_lista)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "14/12/2026")
        self.assertContains(respuesta, "11:00")

    def test_coordinador_accede_detalle_anterior(self):
        self.asignar()
        self.atencion(hora=time(11))

        self.congelar_area()

        respuesta = self.client.get(self.url_detalle)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "14/12/2026")

        self.assertNotContains(
            respuesta,
            "Sin cita registrada",
        )

    def test_otro_coordinador_no_accede(self):
        self.asignar()
        self.atencion(hora=time(11))

        self.congelar_area()

        otra_area = AreaAtencion.objects.create(
            nombre_area="Jurídica",
            descripcion="",
            estado_area=True,
        )

        otro = self.crear_coordinador(
            6,
            "otrocoord@example.com",
            otra_area,
            "coord2",
        )

        self.client.force_login(otro)

        respuesta = self.client.get(self.url_detalle)

        self.assertEqual(respuesta.status_code, 404)


class ProfesionalAreaCongeladaTests(BaseNavegacion):

    def test_profesional_confirma_atencion_anterior(self):
        atencion = self._crear_atencion(
            dias=-1,
            realizada=False,
        )

        area = atencion.solicitud.area
        area.estado_area = False
        area.save(update_fields=["estado_area"])

        url = reverse(
            "solicitudes:confirmar_atencion",
            args=[atencion.id_atencion],
        )

        respuesta = self.client.post(url)

        self.assertRedirects(
            respuesta,
            self.url_detalle,
            fetch_redirect_response=False,
        )

        atencion.refresh_from_db()

        self.assertTrue(atencion.realizada)
        self.assertIsNotNone(
            atencion.fecha_confirmacion
        )

    def test_no_permite_confirmar_atencion_futura(self):
        atencion = self._crear_atencion(
            dias=2,
            realizada=False,
        )

        area = atencion.solicitud.area
        area.estado_area = False
        area.save(update_fields=["estado_area"])

        url = reverse(
            "solicitudes:confirmar_atencion",
            args=[atencion.id_atencion],
        )

        self.client.post(url)

        atencion.refresh_from_db()

        self.assertFalse(atencion.realizada)