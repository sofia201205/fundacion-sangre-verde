from datetime import date, datetime, time, timedelta
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applications.usuarios.models import AreaAtencion, Rol, Usuario

from .models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    DisponibilidadProfesional,
    Solicitud,
    SolicitudAtencion,
)
from .views_reserva import horas_libres

# Miércoles 9 de diciembre de 2026, 08:00: el lunes siguiente es el 14.
AHORA = timezone.make_aware(datetime(2026, 12, 9, 8, 0))
LUNES = date(2026, 12, 14)


def crear_usuario(rol, n, correo):
    return Usuario.objects.create(
        rol=rol, nombres=f"Nombre{n}", apellidos="Prueba", rut=f"4{n}.444.444-4",
        ciudad_residencia="Santiago", correo=correo, telefono="123456789",
        contrasena_hash="hash", tipo_solicitante="Funcionario", estado_cuenta=True,
    )


class ReservaBase(TestCase):
    def setUp(self):
        reloj = mock.patch("django.utils.timezone.now", return_value=AHORA)
        reloj.start()
        self.addCleanup(reloj.stop)
        rol_sol = Rol.objects.create(nombre_rol="Solicitante", descripcion="")
        rol_prof = Rol.objects.create(nombre_rol="Profesional", descripcion="")
        self.area = AreaAtencion.objects.create(nombre_area="Psicología", descripcion="")
        self.solicitante = crear_usuario(rol_sol, 1, "sol@example.com")
        self.otro_solicitante = crear_usuario(rol_sol, 2, "otro@example.com")
        self.profesional = crear_usuario(rol_prof, 3, "prof@example.com")
        User.objects.create_user(username="sol", email="sol@example.com", password="pass12345")
        User.objects.create_user(username="otro", email="otro@example.com", password="pass12345")

        self.solicitud = Solicitud.objects.create(
            solicitante=self.solicitante, area=self.area,
            beneficiario="Nombre1 Prueba", motivo="Necesito orientación", estado="aprobada",
        )
        self.beneficiario = Beneficiario.objects.create(
            usuario=self.solicitante, nombres="Nombre1", apellidos="Prueba", rut="41.444.444-4",
            tipo_beneficiario="Funcionario", vinculo_funcionario="Titular",
        )
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=0, hora_inicio=time(10), hora_fin=time(13),
            duracion_minutos=60,
        )
        self.url = reverse("solicitudes:reservar_hora", args=[self.solicitud.pk])
        self.url_lista = reverse("solicitudes:mis_solicitudes")
        self.client.login(username="sol", password="pass12345")

    def asignar(self):
        self.sa = SolicitudAtencion.objects.create(
            solicitud_origen=self.solicitud, solicitante=self.solicitante,
            beneficiario=self.beneficiario, area=self.area, motivo_consulta="Necesito orientación",
            antecedentes="", fecha_hora_recepcion=AHORA, estado_actual="aprobada",
        )
        AsignacionProfesional.objects.create(
            solicitud=self.sa, profesional=self.profesional, asignador=self.profesional,
            fecha_asignacion=date(2026, 12, 9), estado_asignacion="Asignada",
        )

    def atencion(self, fecha=LUNES, hora=time(10), solicitud=None, **extra):
        return Atencion.objects.create(
            solicitud=solicitud or self.sa, profesional=self.profesional,
            beneficiario=self.beneficiario, fecha_atencion=fecha, hora_atencion=hora,
            tipo_atencion="Entrevista inicial", **extra,
        )


class HorasLibresTests(ReservaBase):
    def test_muestra_las_horas_del_horario_del_profesional(self):
        dias = horas_libres(self.profesional)
        self.assertEqual([d["fecha"] for d in dias], [LUNES, LUNES + timedelta(days=7)])
        self.assertEqual(dias[0]["horas"], [time(10), time(11), time(12)])

    def test_quita_las_horas_ocupadas(self):
        self.asignar()
        self.atencion(hora=time(11))
        self.assertEqual(horas_libres(self.profesional)[0]["horas"], [time(10), time(12)])

    def test_no_cuenta_las_atenciones_anuladas(self):
        self.asignar()
        self.atencion(hora=time(11), activa=False)
        self.assertEqual(horas_libres(self.profesional)[0]["horas"], [time(10), time(11), time(12)])


class ReservarHoraTests(ReservaBase):
    def test_sin_profesional_asignado_no_puede_reservar(self):
        resp = self.client.get(self.url)
        self.assertContains(resp, "Aún no puedes reservar")
        self.assertNotContains(resp, "Confirmar reserva")

    def test_con_profesional_muestra_las_horas_libres(self):
        self.asignar()
        resp = self.client.get(self.url)
        self.assertContains(resp, "Te atenderá <b>Nombre3 Prueba</b>", html=False)
        self.assertContains(resp, 'value="10:00"', html=False)
        self.assertContains(resp, 'value="12:00"', html=False)
        self.assertContains(resp, "Confirmar reserva")

    def test_reservar_crea_la_atencion_para_el_profesional(self):
        self.asignar()
        resp = self.client.post(self.url, {"fecha": "2026-12-14", "hora": "11:00"})
        self.assertRedirects(resp, self.url, fetch_redirect_response=False)
        atencion = Atencion.objects.get(solicitud=self.sa, activa=True)
        self.assertEqual(atencion.profesional, self.profesional)
        self.assertEqual(atencion.beneficiario, self.beneficiario)
        self.assertEqual((atencion.fecha_atencion, atencion.hora_atencion), (LUNES, time(11)))
        self.assertEqual(atencion.tipo_atencion, "Entrevista inicial")
        self.assertContains(self.client.get(self.url), "Tu hora quedó reservada.")

    def test_no_permite_una_hora_ocupada(self):
        self.asignar()
        otra = SolicitudAtencion.objects.create(
            solicitante=self.otro_solicitante, beneficiario=self.beneficiario, area=self.area,
            motivo_consulta="x", antecedentes="", fecha_hora_recepcion=AHORA, estado_actual="aprobada",
        )
        self.atencion(hora=time(11), solicitud=otra)
        self.client.post(self.url, {"fecha": "2026-12-14", "hora": "11:00"})
        self.assertFalse(Atencion.objects.filter(solicitud=self.sa).exists())
        self.assertContains(self.client.get(self.url), "Esa hora ya no está disponible")

    def test_no_permite_una_hora_fuera_del_horario(self):
        self.asignar()
        self.client.post(self.url, {"fecha": "2026-12-15", "hora": "10:00"})
        self.assertFalse(Atencion.objects.filter(solicitud=self.sa).exists())

    def test_con_hora_reservada_la_muestra_y_permite_cambiarla(self):
        self.asignar()
        self.atencion(hora=time(10))
        resp = self.client.get(self.url)
        self.assertContains(resp, "Tu hora")
        self.assertContains(resp, "Cambiar hora")
        resp = self.client.get(self.url + "?cambiar=1")
        self.assertContains(resp, "Elige tu nueva hora")
        self.assertContains(resp, 'value="10:00"', html=False)

    def test_cambiar_hora_actualiza_la_misma_atencion(self):
        self.asignar()
        atencion = self.atencion(hora=time(10))
        self.client.post(self.url, {"fecha": "2026-12-14", "hora": "12:00"})
        atencion.refresh_from_db()
        self.assertEqual(atencion.hora_atencion, time(12))
        self.assertEqual(Atencion.objects.filter(solicitud=self.sa).count(), 1)

    def test_atencion_realizada_no_se_puede_cambiar(self):
        self.asignar()
        self.atencion(fecha=date(2026, 12, 7), realizada=True)
        resp = self.client.get(self.url)
        self.assertContains(resp, "Tu atención ya se realizó")
        self.client.post(self.url, {"fecha": "2026-12-14", "hora": "12:00"})
        self.assertEqual(Atencion.objects.get(solicitud=self.sa).fecha_atencion, date(2026, 12, 7))

    def test_otro_solicitante_no_puede_ver_la_reserva(self):
        self.asignar()
        self.client.login(username="otro", password="pass12345")
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.post(self.url, {"fecha": "2026-12-14", "hora": "10:00"})
        self.assertFalse(Atencion.objects.filter(solicitud=self.sa).exists())


class MisSolicitudesTests(ReservaBase):
    def test_sin_asignar_muestra_esperando(self):
        self.assertContains(self.client.get(self.url_lista), "Esperando asignación")

    def test_asignada_muestra_boton_reservar(self):
        self.asignar()
        self.assertContains(self.client.get(self.url_lista), f'href="{self.url}" class="reserva-btn">Reservar hora', html=False)

    def test_reservada_muestra_la_fecha(self):
        self.asignar()
        self.atencion(hora=time(11))
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, "Lun 14 dic · 11:00")
        self.assertContains(resp, ">Cambiar</a>", html=False)


class PorConfirmarTests(ReservaBase):
    """Revisión de Sofía (1): pasada la fecha, el solicitante no ve "realizada"
    hasta que la profesional lo confirme."""

    def test_reserva_pasada_sin_confirmar_dice_por_confirmar(self):
        self.asignar()
        self.atencion(fecha=date(2026, 12, 7))
        resp = self.client.get(self.url)
        self.assertNotContains(resp, "Tu atención ya se realizó")
        self.assertContains(resp, "La profesional está confirmando si se realizó")

    def test_reserva_pasada_no_se_puede_cambiar(self):
        self.asignar()
        self.atencion(fecha=date(2026, 12, 7))
        self.client.post(self.url, {"fecha": "2026-12-14", "hora": "12:00"})
        self.assertEqual(Atencion.objects.get(solicitud=self.sa).fecha_atencion, date(2026, 12, 7))

    def test_mis_solicitudes_muestra_por_confirmar(self):
        self.asignar()
        self.atencion(fecha=date(2026, 12, 7))
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, "Por confirmar")
        self.assertNotContains(resp, "Realizada")

    def test_confirmada_si_dice_realizada(self):
        self.asignar()
        self.atencion(fecha=date(2026, 12, 7), realizada=True)
        self.assertContains(self.client.get(self.url_lista), "Realizada")

