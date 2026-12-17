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
    def test_sin_horarios_pide_configurarlos(self):
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Esperando reserva")
        self.assertContains(resp, "Revisa tus horarios en Mi disponibilidad")
        self.assertNotContains(resp, "Agendar atención")

    def test_sin_atencion_ofrece_agendar(self):
        from .models import DisponibilidadProfesional

        manana = timezone.localdate() + timedelta(days=1)
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=manana.weekday(),
            hora_inicio=time(9, 0), hora_fin=time(11, 0), duracion_minutos=60,
        )
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Todavía no se reserva la hora.")
        self.assertContains(resp, "¿No puede reservar por su cuenta? Agéndala tú")
        self.assertContains(resp, 'name="hora_atencion" value="09:00"', html=False)
        self.assertContains(resp, "Esperando reserva")
        self.assertContains(resp, "Agendar atención")
        self.assertContains(resp, f'name="beneficiario" value="{self.beneficiario.pk}"')

    def test_atencion_futura_aparece_como_agendada(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, ">Agendada<")
        self.assertContains(resp, "Después de la atención, vuelve aquí para confirmarla.")
        self.assertNotContains(resp, ">Realizada<")
        self.assertContains(resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))

    def test_atencion_pasada_aparece_como_atendida(self):
        atencion = self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, ">Realizada<")
        self.assertContains(resp, "Ver en el historial")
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
        self.assertContains(resp, "Esperando reserva")
        self.assertNotContains(resp, "aprobada")

    def test_agendada_sigue_por_atender_con_su_fecha(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["agendadas"]), 1)
        self.assertEqual(len(resp.context["atendidas"]), 0)
        self.assertEqual(resp.context["por_atender"], 1)
        self.assertContains(resp, "Agendadas")
        self.assertContains(resp, " a las 10:00")
        self.assertContains(resp, ">Ver detalle</a>", html=False)

    def test_realizada_sale_de_la_lista(self):
        self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["atendidas"]), 1)
        self.assertEqual(resp.context["por_atender"], 0)
        self.assertNotContains(resp, self.url_detalle)
        self.assertNotContains(resp, "ya atendida")
        self.assertContains(resp, "No tienes atenciones agendadas")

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
        """Revisión de Sofía: una atención futura no debe quedar en el historial."""
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["realizadas"]), 0)
        self.assertContains(resp, "Todavía no tienes atenciones realizadas")
        self.assertNotContains(resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))

    def test_realizada_aparece_en_la_tabla(self):
        self._crear_atencion(dias=-3)
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["realizadas"]), 1)
        self.assertContains(resp, f'href="{self.url_detalle}"', count=1)
        self.assertContains(resp, ">Editar</a>", html=False)

    def test_anuladas_van_aparte(self):
        self._crear_atencion(activa=False, dias=-5)
        self._crear_atencion(dias=-3, hora=time(11, 0))
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["anuladas"]), 1)
        self.assertContains(resp, "Anuladas o no realizadas (1)")

    def test_editar_tiene_un_solo_boton_anular(self):
        atencion = self._crear_atencion(dias=3)
        resp = self.client.get(reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))
        self.assertContains(resp, ">Anular atención</button>", count=1)
        self.assertContains(resp, f'href="{self.url_detalle}"')


def _horario_todos_los_dias(profesional, inicio, fin, duracion=60):
    from .models import DisponibilidadProfesional

    for dia in range(7):
        DisponibilidadProfesional.objects.create(
            profesional=profesional, dia_semana=dia, hora_inicio=inicio, hora_fin=fin,
            duracion_minutos=duracion,
        )


class AgendarAtencionTests(BaseNavegacion):
    def setUp(self):
        super().setUp()
        _horario_todos_los_dias(self.profesional, time(8, 0), time(20, 0))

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
        self.assertContains(self.client.get(resp.url), "Se cruza con tu atención del")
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

    def setUp(self):
        super().setUp()
        # Citas de una hora que parten a la media hora: 08:30, 09:30, 10:30...
        _horario_todos_los_dias(self.profesional, time(8, 30), time(20, 30))

    def _solo_este_horario(self):
        from .models import DisponibilidadProfesional

        DisponibilidadProfesional.objects.all().delete()

    def _intentar(self, hora, dias=2):
        """True si la atención quedó agendada."""
        solicitud = self._nueva_solicitud()
        self.ultima = self._post_registrar(solicitud, dias=dias, hora=hora)
        return Atencion.objects.filter(solicitud=solicitud, activa=True).exists()

    def test_cada_cita_dura_lo_que_indica_el_horario(self):
        self._crear_atencion(dias=2, hora=time(10, 0))
        self.assertFalse(self._intentar("10:30"))  # 10:30-11:30 se cruza con 10:00-11:00
        self.assertFalse(self._intentar("09:30"))  # 09:30-10:30 se cruza con 10:00-11:00
        self.assertTrue(self._intentar("11:30"))

    def test_sin_horarios_no_se_puede_agendar(self):
        self._solo_este_horario()
        self.assertFalse(self._intentar("10:00"))
        self.assertContains(self.client.get(self.ultima.url), "Configura tus horarios en Mi disponibilidad")

    def test_usa_la_duracion_del_horario_del_profesional(self):
        from .models import DisponibilidadProfesional

        self._solo_este_horario()
        fecha = timezone.localdate() + timedelta(days=2)
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=fecha.weekday(),
            hora_inicio=time(9, 0), hora_fin=time(13, 0), duracion_minutos=45,
        )
        self._crear_atencion(dias=2, hora=time(10, 0))
        self.assertFalse(self._intentar("09:45"))  # se cruza con la de las 10:00
        self.assertContains(self.client.get(self.ultima.url), "de 10:00 a 10:45")
        self.assertTrue(self._intentar("11:15"))

    def test_no_permite_horas_fuera_del_horario(self):
        from .models import DisponibilidadProfesional

        self._solo_este_horario()
        fecha = timezone.localdate() + timedelta(days=2)
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=fecha.weekday(),
            hora_inicio=time(9, 0), hora_fin=time(13, 0), duracion_minutos=60,
        )
        self.assertFalse(self._intentar("20:00"))
        self.assertContains(self.client.get(self.ultima.url), "fuera de tus horarios de atención")
        self.assertTrue(self._intentar("11:00"))

    def test_otro_dia_a_la_misma_hora_si_se_permite(self):
        self._crear_atencion(dias=2, hora=time(10, 30))
        self.assertTrue(self._intentar("10:30", dias=3))


class ConfirmarAtencionTests(BaseNavegacion):
    """Entrega final: el profesional confirma que la atención se realizó."""

    def _url(self, atencion):
        return reverse("solicitudes:confirmar_atencion", args=[atencion.id_atencion])

    def test_atencion_pasada_sin_confirmar_queda_por_confirmar(self):
        self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Por confirmar")
        self.assertContains(resp, "Sí, se realizó")
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["atendidas"]), 0)
        self.assertContains(resp, "Por confirmar")
        self.assertContains(resp, "Fue el ")
        self.assertContains(resp, ">Se realizó</button>", html=False)
        self.assertContains(resp, "Ver detalle")
        resp = self.client.get(self.url_historial)
        self.assertEqual(len(resp.context["realizadas"]), 0)
        self.assertContains(resp, "1 atención por confirmar")

    def test_confirmar_la_marca_como_realizada(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.post(self._url(atencion))
        self.assertRedirects(resp, self.url_detalle)
        atencion.refresh_from_db()
        self.assertTrue(atencion.realizada)
        self.assertIsNotNone(atencion.fecha_confirmacion)
        self.assertEqual(len(self.client.get(self.url_lista).context["atendidas"]), 1)
        self.assertEqual(len(self.client.get(self.url_historial).context["realizadas"]), 1)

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



class CambiarAtencionTests(BaseNavegacion):
    """Cambiar fecha u hora: solo horas libres y nunca una atención ya realizada."""

    def _horario_manana(self):
        from .models import DisponibilidadProfesional

        manana = timezone.localdate() + timedelta(days=1)
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=manana.weekday(),
            hora_inicio=time(9, 0), hora_fin=time(12, 0), duracion_minutos=60,
        )
        return manana

    def test_realizada_se_edita_con_fecha_pasada(self):
        atencion = self._crear_atencion(dias=-3)
        url = reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        resp = self.client.get(url)
        self.assertContains(resp, "Editar atención")
        self.assertContains(resp, "Selecciona la fecha en que se realizó la atención.")
        self.assertContains(resp, ">Anular atención</button>", count=1, html=False)
        nueva = timezone.localdate() - timedelta(days=4)
        resp = self.client.post(url, {
            "fecha_atencion": nueva.isoformat(), "hora_atencion": "09:00",
            "beneficiario": self.beneficiario.pk, "tipo_atencion": "Asesoría legal",
        })
        self.assertRedirects(resp, self.url_historial, fetch_redirect_response=False)
        atencion.refresh_from_db()
        self.assertEqual((atencion.fecha_atencion, atencion.tipo_atencion), (nueva, "Asesoría legal"))

    def test_realizada_no_acepta_fecha_futura(self):
        atencion = self._crear_atencion(dias=-3)
        manana = timezone.localdate() + timedelta(days=1)
        resp = self.client.post(reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]), {
            "fecha_atencion": manana.isoformat(), "hora_atencion": "09:00",
            "beneficiario": self.beneficiario.pk, "tipo_atencion": "Asesoría legal",
        })
        self.assertContains(resp, "no puede tener fecha u hora futura")
        atencion.refresh_from_db()
        self.assertNotEqual(atencion.fecha_atencion, manana)

    def test_muestra_solo_horas_libres_y_vuelve_al_detalle(self):
        manana = self._horario_manana()
        atencion = self._crear_atencion(dias=1, hora=time(9, 0))
        url = reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        resp = self.client.get(url)
        self.assertContains(resp, "Cambiar fecha u hora")
        self.assertContains(resp, 'value="10:00"', html=False)
        resp = self.client.post(url, {
            "fecha_atencion": manana.isoformat(), "hora_atencion": "11:00",
            "beneficiario": self.beneficiario.pk, "tipo_atencion": "Entrevista inicial",
        })
        self.assertRedirects(resp, self.url_detalle, fetch_redirect_response=False)
        atencion.refresh_from_db()
        self.assertEqual(atencion.hora_atencion, time(11, 0))

    def test_anular_vuelve_al_detalle(self):
        atencion = self._crear_atencion(dias=2)
        resp = self.client.post(reverse("solicitudes:eliminar_atencion", args=[atencion.id_atencion]))
        self.assertRedirects(resp, self.url_detalle, fetch_redirect_response=False)
        atencion.refresh_from_db()
        self.assertFalse(atencion.activa)



class OrdenListaTests(BaseNavegacion):
    def test_esperando_reserva_va_plegado_al_final(self):
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, '<details class="as-grupo as-esperando" id="g-agendar">', html=False)

    def test_grupos_en_orden_de_urgencia(self):
        self._crear_atencion(dias=-1, realizada=False)
        self._crear_atencion(dias=2, solicitud=self._nueva_solicitud())
        self._nueva_solicitud()
        html = self.client.get(self.url_lista).content.decode()
        self.assertLess(html.index('id="g-confirmar"'), html.index('id="g-agendadas"'))
        self.assertLess(html.index('id="g-agendadas"'), html.index('id="g-agendar"'))



class NoRealizadaTests(BaseNavegacion):
    def _url(self, atencion):
        return reverse("solicitudes:atencion_no_realizada", args=[atencion.id_atencion])

    def test_confirmar_desde_la_lista_vuelve_a_la_lista(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.post(reverse("solicitudes:confirmar_atencion", args=[atencion.id_atencion]), {"volver": "lista"})
        self.assertRedirects(resp, self.url_lista, fetch_redirect_response=False)
        atencion.refresh_from_db()
        self.assertTrue(atencion.realizada)

    def test_detalle_pregunta_si_se_realizo(self):
        self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Sí, se realizó")
        self.assertContains(resp, "No se realizó")

    def test_no_realizada_la_anula_y_vuelve_a_esperar_reserva(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.post(self._url(atencion), follow=True)
        self.assertRedirects(resp, self.url_detalle)
        self.assertContains(resp, "registrada como no realizada")
        atencion.refresh_from_db()
        self.assertFalse(atencion.activa)
        self.assertFalse(atencion.realizada)
        self.assertEqual(len(self.client.get(self.url_lista).context["pendientes"]), 1)

    def test_no_se_puede_marcar_antes_de_la_fecha(self):
        atencion = self._crear_atencion(dias=2)
        self.client.post(self._url(atencion))
        atencion.refresh_from_db()
        self.assertTrue(atencion.activa)

    def test_no_se_puede_marcar_una_realizada(self):
        atencion = self._crear_atencion(dias=-3)
        self.client.post(self._url(atencion))
        atencion.refresh_from_db()
        self.assertTrue(atencion.activa)

    def test_solo_por_post(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        self.assertEqual(self.client.get(self._url(atencion)).status_code, 403)

    def test_otro_profesional_no_puede_marcarla_como_no_realizada(self):
        atencion = self._crear_atencion(dias=-1, realizada=False)
        crear_profesional(self.profesional.rol, 2)
        self.client.logout()
        self.client.login(username="nav2", password="pass12345")
        self.assertEqual(self.client.post(self._url(atencion)).status_code, 404)
        atencion.refresh_from_db()
        self.assertTrue(atencion.activa)
        self.assertFalse(atencion.no_realizada)

    def test_historial_distingue_no_realizada_de_anulada(self):
        no_vino = self._crear_atencion(dias=-1, realizada=False)
        self.client.post(self._url(no_vino))
        no_vino.refresh_from_db()
        self.assertTrue(no_vino.no_realizada)
        anulada = self._crear_atencion(dias=2, solicitud=self._nueva_solicitud())
        self.client.post(reverse("solicitudes:eliminar_atencion", args=[anulada.id_atencion]))
        anulada.refresh_from_db()
        self.assertFalse(anulada.activa)
        self.assertFalse(anulada.no_realizada)
        resp = self.client.get(self.url_historial)
        self.assertContains(resp, "No realizada")
        self.assertContains(resp, "Anulada")



class HoyMananaTests(BaseNavegacion):
    def test_agendada_de_manana_dice_manana(self):
        self._crear_atencion(dias=1)
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, '<strong class="as-cuando">Mañana</strong> a las 10:00', html=False)

    def test_confirmar_pide_confirmacion(self):
        self._crear_atencion(dias=-1, realizada=False)
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, "¿Confirmas que la atención de Bene Ficiario")
