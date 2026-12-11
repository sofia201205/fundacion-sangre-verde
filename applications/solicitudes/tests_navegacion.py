from datetime import date, datetime, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applications.usuarios.models import AreaAtencion, Rol, Usuario

from .models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    SolicitudAtencion,
    VinculoProfesional,
)


def crear_profesional(rol, n):
    usuario = Usuario.objects.create(
        rol=rol,
        nombres=f"Profesional{n}",
        apellidos="Prueba",
        rut=f"3{n}.333.333-3",
        ciudad_residencia="Santiago",
        correo=f"nav{n}@example.com",
        telefono="123456789",
        contrasena_hash="hash",
        tipo_solicitante="Funcionario",
        estado_cuenta=True,
    )
    user = User.objects.create_user(username=f"nav{n}", password="pass12345")
    VinculoProfesional.objects.create(user=user, usuario=usuario)
    return usuario


class BaseNavegacion(TestCase):
    """Datos comunes: un profesional con una solicitud asignada."""

    def setUp(self):
        rol = Rol.objects.create(nombre_rol="Profesional", descripcion="")
        self.profesional = crear_profesional(rol, 1)
        self.area = AreaAtencion.objects.create(nombre_area="Psicología", descripcion="")
        self.beneficiario = Beneficiario.objects.create(
            nombres="Bene", apellidos="Ficiario", rut="22.222.222-2",
            tipo_beneficiario="Titular", vinculo_funcionario="Titular",
        )
        self.solicitud = self._nueva_solicitud()
        self.asignacion = AsignacionProfesional.objects.get(solicitud=self.solicitud)
        self.url_detalle = reverse("solicitudes:detalle_solicitud", args=[self.solicitud.id_solicitud])
        self.url_lista = reverse("solicitudes:solicitudes_asignadas")
        self.url_historial = reverse("solicitudes:historial_atenciones")
        self.client.login(username="nav1", password="pass12345")

    def _nueva_solicitud(self):
        solicitud = SolicitudAtencion.objects.create(
            solicitante=self.profesional, beneficiario=self.beneficiario, area=self.area,
            motivo_consulta="Motivo", antecedentes="",
            fecha_hora_recepcion=timezone.make_aware(datetime(2026, 12, 1, 9, 0)),
            estado_actual="Asignada",
        )
        AsignacionProfesional.objects.create(
            solicitud=solicitud, profesional=self.profesional, asignador=self.profesional,
            fecha_asignacion=date(2026, 12, 1), estado_asignacion="Asignada",
        )
        return solicitud

    def _crear_atencion(self, activa=True, dias=-3, hora=time(10, 0), solicitud=None, realizada=None):
        """dias < 0: atención que ya ocurrió (por defecto, confirmada como realizada);
        dias > 0: atención agendada."""
        if realizada is None:
            realizada = dias < 0
        return Atencion.objects.create(
            solicitud=solicitud or self.solicitud, profesional=self.profesional,
            beneficiario=self.beneficiario,
            fecha_atencion=timezone.localdate() + timedelta(days=dias),
            hora_atencion=hora, tipo_atencion="Entrevista inicial", activa=activa,
            realizada=realizada,
        )

    def _post_registrar(self, solicitud, dias=1, hora="10:00"):
        url = reverse("solicitudes:registrar_atencion", args=[solicitud.id_solicitud])
        return self.client.post(url, {
            "fecha_atencion": (timezone.localdate() + timedelta(days=dias)).isoformat(),
            "hora_atencion": hora,
            "beneficiario": self.beneficiario.pk,
            "tipo_atencion": "Entrevista inicial",
        })


class DetalleSolicitudTests(BaseNavegacion):
    def test_sin_atencion_ofrece_agendar(self):
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Pendiente")
        self.assertContains(resp, "Agendar atención")
        self.assertContains(resp, f'name="beneficiario" value="{self.beneficiario.pk}"')

    def test_atencion_futura_aparece_como_agendada(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Agendada")
        self.assertContains(resp, "Atención agendada")
        self.assertNotContains(resp, ">Realizada<")
        self.assertContains(resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))

    def test_atencion_pasada_aparece_como_atendida(self):
        atencion = self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, ">Realizada<")
        self.assertContains(resp, "Ver en atenciones realizadas")
        self.assertNotContains(resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))

    def test_asignacion_cerrada_no_ofrece_acciones(self):
        self._crear_atencion(dias=3)
        self.asignacion.estado_asignacion = "Finalizada"
        self.asignacion.save()
        resp = self.client.get(self.url_detalle)
        self.assertNotContains(resp, "Cambiar fecha u hora")
        self.assertNotContains(resp, "Agendar atención")


class ListaSolicitudesTests(BaseNavegacion):
    def test_sin_atencion_aparece_por_atender(self):
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["pendientes"]), 1)
        self.assertContains(resp, "Abrir y atender")

    def test_agendada_sigue_por_atender_con_su_fecha(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["agendadas"]), 1)
        self.assertEqual(len(resp.context["atendidas"]), 0)
        self.assertEqual(resp.context["por_atender"], 1)
        self.assertContains(resp, f"Atención agendada: {atencion.fecha_atencion:%d/%m/%Y} a las 10:00")

    def test_realizada_sale_de_la_lista(self):
        self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["atendidas"]), 1)
        self.assertEqual(resp.context["por_atender"], 0)
        self.assertNotContains(resp, self.url_detalle)
        self.assertContains(resp, "solicitud ya atendida")

    def test_anulada_vuelve_por_atender(self):
        self._crear_atencion(activa=False, dias=-3)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["pendientes"]), 1)

    def test_no_muestra_el_motivo_de_consulta(self):
        self.solicitud.motivo_consulta = "Texto sensible del motivo"
        self.solicitud.save()
        resp = self.client.get(self.url_lista)
        self.assertNotContains(resp, "Texto sensible del motivo")


class HistorialTests(BaseNavegacion):
    def test_agendada_no_aparece_como_realizada(self):
        """Revisión de Sofía: una atención futura no debe quedar en Atenciones realizadas."""
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["activas"]), 0)
        self.assertEqual(len(resp.context["proximas"]), 1)
        self.assertContains(resp, "Próximas atenciones")
        self.assertContains(resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))

    def test_realizada_aparece_en_la_tabla(self):
        self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["activas"]), 1)
        self.assertEqual(len(resp.context["proximas"]), 0)
        self.assertContains(resp, f'href="{self.url_detalle}"', count=1)

    def test_anuladas_van_aparte(self):
        self._crear_atencion(activa=False, dias=-5)
        self._crear_atencion(dias=-3, hora=time(11, 0))
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["anuladas"]), 1)
        self.assertContains(resp, "Ver atenciones anuladas (1)")

    def test_editar_tiene_un_solo_boton_anular(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))
        self.assertContains(resp, ">Anular atención</button>", count=1)
        self.assertContains(resp, f'href="{self.url_detalle}"')


class AgendarAtencionTests(BaseNavegacion):
    def test_agendar_guarda_los_cuatro_datos_y_vuelve_al_detalle(self):
        resp = self._post_registrar(self.solicitud, dias=1)
        if resp.status_code == 200:
            self.fail(f"El formulario fue rechazado: {resp.context['form'].errors.as_text()}")
        self.assertRedirects(resp, self.url_detalle)
        atencion = Atencion.objects.get(solicitud=self.solicitud, activa=True)
        self.assertEqual(atencion.fecha_atencion, timezone.localdate() + timedelta(days=1))
        self.assertEqual(atencion.hora_atencion, time(10, 0))
        self.assertEqual(atencion.beneficiario, self.beneficiario)
        self.assertEqual(atencion.tipo_atencion, "Entrevista inicial")

    def test_sin_hora_no_se_registra(self):
        url = reverse("solicitudes:registrar_atencion", args=[self.solicitud.id_solicitud])
        self.client.post(url, {
            "fecha_atencion": (timezone.localdate() + timedelta(days=1)).isoformat(),
            "beneficiario": self.beneficiario.pk,
            "tipo_atencion": "Entrevista inicial",
        })
        self.assertFalse(Atencion.objects.filter(solicitud=self.solicitud).exists())

    def test_no_permite_dos_atenciones_a_la_misma_hora(self):
        """Revisión de Sofía: dos solicitudes no pueden quedar el mismo día a la misma hora."""
        self._post_registrar(self.solicitud, dias=2, hora="10:00")
        otra = self._nueva_solicitud()
        resp = self._post_registrar(otra, dias=2, hora="10:00")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Se cruza con tu atención del")
        self.assertFalse(Atencion.objects.filter(solicitud=otra).exists())

    def test_otra_hora_el_mismo_dia_si_se_permite(self):
        self._post_registrar(self.solicitud, dias=2, hora="10:00")
        otra = self._nueva_solicitud()
        resp = self._post_registrar(otra, dias=2, hora="11:00")
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Atencion.objects.filter(solicitud=otra, activa=True).exists())

    def test_una_anulada_no_ocupa_la_hora(self):
        self._crear_atencion(activa=False, dias=2, hora=time(10, 0))
        otra = self._nueva_solicitud()
        resp = self._post_registrar(otra, dias=2, hora="10:00")
        self.assertEqual(resp.status_code, 302)

    def test_editar_no_permite_mover_a_una_hora_ocupada(self):
        self._crear_atencion(dias=2, hora=time(10, 0))
        otra = self._nueva_solicitud()
        movida = self._crear_atencion(dias=2, hora=time(11, 0), solicitud=otra)
        url = reverse("solicitudes:editar_atencion", args=[movida.id_atencion])
        resp = self.client.post(url, {
            "fecha_atencion": movida.fecha_atencion.isoformat(),
            "hora_atencion": "10:00",
            "beneficiario": self.beneficiario.pk,
            "tipo_atencion": "Entrevista inicial",
        })
        self.assertContains(resp, "Se cruza con tu atención del")
        movida.refresh_from_db()
        self.assertEqual(movida.hora_atencion, time(11, 0))

    def test_editar_sin_cambiar_la_hora_si_se_permite(self):
        atencion = self._crear_atencion(dias=2, hora=time(10, 0))
        url = reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        resp = self.client.post(url, {
            "fecha_atencion": atencion.fecha_atencion.isoformat(),
            "hora_atencion": "10:00",
            "beneficiario": self.beneficiario.pk,
            "tipo_atencion": "Sesión de seguimiento",
        })
        self.assertEqual(resp.status_code, 302)
        atencion.refresh_from_db()
        self.assertEqual(atencion.tipo_atencion, "Sesión de seguimiento")


class CalendarioCitasTests(BaseNavegacion):
    def test_muestra_todas_las_citas_de_una_misma_hora(self):
        """Revisión de Sofía: si hay dos citas a la misma hora, se ven las dos (datos antiguos)."""
        primera = self._crear_atencion(dias=2, hora=time(10, 0))
        otra = self._nueva_solicitud()
        segunda = self._crear_atencion(dias=2, hora=time(10, 0), solicitud=otra)
        dia = primera.fecha_atencion.isoformat()
        resp = self.client.get(reverse("solicitudes:mi_disponibilidad"), {"dia": dia})
        self.assertContains(resp, f"Solicitud #{primera.solicitud_id}")
        self.assertContains(resp, f"Solicitud #{segunda.solicitud_id}")
        self.assertContains(resp, '<li class="ocupada">', count=2, html=False)

    def test_distingue_agendada_y_realizada(self):
        futura = self._crear_atencion(dias=2)
        resp = self.client.get(reverse("solicitudes:mi_disponibilidad"), {"dia": futura.fecha_atencion.isoformat()})
        self.assertContains(resp, "· Agendada")
        pasada = self._crear_atencion(dias=-2, solicitud=self._nueva_solicitud())
        resp = self.client.get(reverse("solicitudes:mi_disponibilidad"), {"dia": pasada.fecha_atencion.isoformat()})
        self.assertContains(resp, "· Realizada")

    def test_calendario_enlaza_a_la_solicitud(self):
        atencion = self._crear_atencion(dias=2)
        resp = self.client.get(reverse("solicitudes:mi_disponibilidad"), {"dia": atencion.fecha_atencion.isoformat()})
        self.assertContains(resp, f'href="{self.url_detalle}"')


class SuperposicionTests(BaseNavegacion):
    """Entrega final: no se permiten atenciones que se superpongan, según la duración de la cita."""

    def _intentar(self, hora, dias=2):
        return self._post_registrar(self._nueva_solicitud(), dias=dias, hora=hora)

    def test_sin_horario_cada_cita_dura_una_hora(self):
        self._crear_atencion(dias=2, hora=time(10, 0))
        self.assertEqual(self._intentar("10:30").status_code, 200)
        self.assertEqual(self._intentar("09:30").status_code, 200)
        self.assertEqual(self._intentar("11:00").status_code, 302)

    def test_usa_la_duracion_del_horario_del_profesional(self):
        from .models import DisponibilidadProfesional

        fecha = timezone.localdate() + timedelta(days=2)
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=fecha.weekday(),
            hora_inicio=time(9, 0), hora_fin=time(13, 0), duracion_minutos=45,
        )
        self._crear_atencion(dias=2, hora=time(10, 0))
        resp = self._intentar("10:30")
        self.assertContains(resp, "de 10:00 a 10:45")
        self.assertEqual(self._intentar("10:45").status_code, 302)

    def test_otro_dia_a_la_misma_hora_si_se_permite(self):
        self._crear_atencion(dias=2, hora=time(10, 0))
        self.assertEqual(self._intentar("10:00", dias=3).status_code, 302)


class ConfirmarAtencionTests(BaseNavegacion):
    """Entrega final: el profesional confirma que la atención se realizó."""

    def _url(self, atencion):
        return reverse("solicitudes:confirmar_atencion", args=[atencion.id_atencion])

    def test_atencion_pasada_sin_confirmar_queda_por_confirmar(self):
        self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Por confirmar")
        self.assertContains(resp, "Confirmar atención realizada")
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["atendidas"]), 0)
        self.assertContains(resp, "Falta confirmar la atención del")
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["activas"]), 0)
        self.assertContains(resp, "Por confirmar")

    def test_confirmar_la_marca_como_realizada(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.post(self._url(atencion))
        self.assertRedirects(resp, self.url_detalle)
        atencion.refresh_from_db()
        self.assertTrue(atencion.realizada)
        self.assertIsNotNone(atencion.fecha_confirmacion)
        self.assertEqual(len(self.client.get(self.url_lista).context["atendidas"]), 1)
        self.assertEqual(len(self.client.get(self.url_historial).context["activas"]), 1)

    def test_no_se_puede_confirmar_antes_de_que_ocurra(self):
        atencion = self._crear_atencion(dias=2)
        self.client.post(self._url(atencion))
        atencion.refresh_from_db()
        self.assertFalse(atencion.realizada)

    def test_solo_por_post(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        self.assertEqual(self.client.get(self._url(atencion)).status_code, 403)

    def test_otro_profesional_no_puede_confirmar(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        crear_profesional(self.profesional.rol, 2)
        self.client.logout()
        self.client.login(username="nav2", password="pass12345")
        self.assertEqual(self.client.post(self._url(atencion)).status_code, 404)
        atencion.refresh_from_db()
        self.assertFalse(atencion.realizada)
