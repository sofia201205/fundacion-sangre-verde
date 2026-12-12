from datetime import time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.models import Rol, Usuario

from .models import DisponibilidadProfesional, VinculoProfesional


def crear_profesional(rol, n):
    usuario = Usuario.objects.create(
        rol=rol,
        nombres=f"Profesional{n}",
        apellidos="Prueba",
        rut=f"1{n}.111.111-1",
        ciudad_residencia="Santiago",
        correo=f"profesional{n}@example.com",
        telefono="123456789",
        contrasena_hash="hash",
        tipo_solicitante="Funcionario",
        estado_cuenta=True,
    )
    user = User.objects.create_user(username=f"prof{n}", password="pass12345")
    VinculoProfesional.objects.create(user=user, usuario=usuario)
    return usuario


class DisponibilidadProfesionalTests(TestCase):
    def setUp(self):
        rol_profesional = Rol.objects.create(nombre_rol="Profesional", descripcion="")
        self.profesional = crear_profesional(rol_profesional, 1)
        self.otro_profesional = crear_profesional(rol_profesional, 2)
        self.url = reverse("solicitudes:mi_disponibilidad")

    def _datos(self, **cambios):
        datos = {
            "dias": ["0"],
            "hora_inicio": "09:00",
            "hora_fin": "12:00",
            "duracion_minutos": 60,
        }
        datos.update(cambios)
        return datos

    def test_requiere_iniciar_sesion(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("solicitudes:ingresar"), resp.url)

    def test_usuario_sin_rol_profesional_no_accede(self):
        User.objects.create_user(username="visitante", password="pass12345")
        self.client.login(username="visitante", password="pass12345")
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_profesional_ve_su_pagina(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Agregar horario")
        self.assertContains(resp, "Aún no has configurado tu disponibilidad")

    def test_registrar_disponibilidad(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos())
        self.assertRedirects(resp, self.url)
        disp = DisponibilidadProfesional.objects.get(profesional=self.profesional)
        self.assertEqual(disp.dia_semana, 0)
        self.assertEqual(disp.hora_inicio, time(9, 0))
        self.assertEqual(disp.hora_fin, time(12, 0))

    def test_hora_fin_debe_ser_mayor_que_inicio(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos(hora_inicio="12:00", hora_fin="09:00"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "La hora de término debe ser posterior")
        self.assertFalse(DisponibilidadProfesional.objects.exists())

    def test_horario_mas_corto_que_la_duracion(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos(hora_inicio="09:00", hora_fin="09:30", duracion_minutos=60))
        self.assertContains(resp, "más corto que la duración")
        self.assertFalse(DisponibilidadProfesional.objects.exists())

    def test_no_permite_horarios_que_se_cruzan(self):
        self.client.login(username="prof1", password="pass12345")
        self.client.post(self.url, self._datos())
        resp = self.client.post(self.url, self._datos(hora_inicio="11:00", hora_fin="13:00"))
        self.assertContains(resp, "se cruza con otro")
        self.assertEqual(DisponibilidadProfesional.objects.count(), 1)

    def test_permite_dos_horarios_el_mismo_dia_sin_cruce(self):
        self.client.login(username="prof1", password="pass12345")
        self.client.post(self.url, self._datos())
        self.client.post(self.url, self._datos(hora_inicio="15:00", hora_fin="18:00"))
        self.assertEqual(DisponibilidadProfesional.objects.filter(profesional=self.profesional).count(), 2)

    def test_otro_profesional_puede_usar_el_mismo_horario(self):
        DisponibilidadProfesional.objects.create(
            profesional=self.otro_profesional, dia_semana=0, hora_inicio=time(9), hora_fin=time(12)
        )
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos())
        self.assertRedirects(resp, self.url)

    def test_solo_ve_su_propia_disponibilidad(self):
        DisponibilidadProfesional.objects.create(
            profesional=self.otro_profesional, dia_semana=3, hora_inicio=time(16), hora_fin=time(19)
        )
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.get(self.url)
        self.assertNotContains(resp, "16:00 – 19:00")

    def test_quitar_disponibilidad(self):
        disp = DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=0, hora_inicio=time(9), hora_fin=time(12)
        )
        self.client.login(username="prof1", password="pass12345")
        url = reverse("solicitudes:eliminar_disponibilidad", args=[disp.id_disponibilidad])
        self.assertRedirects(self.client.post(url), self.url)
        disp.refresh_from_db()
        self.assertFalse(disp.activa)

    def test_no_puede_quitar_disponibilidad_de_otro(self):
        disp = DisponibilidadProfesional.objects.create(
            profesional=self.otro_profesional, dia_semana=0, hora_inicio=time(9), hora_fin=time(12)
        )
        self.client.login(username="prof1", password="pass12345")
        url = reverse("solicitudes:eliminar_disponibilidad", args=[disp.id_disponibilidad])
        self.assertEqual(self.client.post(url).status_code, 404)
        disp.refresh_from_db()
        self.assertTrue(disp.activa)

    def test_quitar_requiere_post(self):
        disp = DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=0, hora_inicio=time(9), hora_fin=time(12)
        )
        self.client.login(username="prof1", password="pass12345")
        url = reverse("solicitudes:eliminar_disponibilidad", args=[disp.id_disponibilidad])
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_registrar_varios_dias_a_la_vez(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos(dias=["0", "2", "4"]))
        self.assertRedirects(resp, self.url)
        dias = list(
            DisponibilidadProfesional.objects.filter(profesional=self.profesional).values_list("dia_semana", flat=True)
        )
        self.assertEqual(dias, [0, 2, 4])

    def test_debe_elegir_al_menos_un_dia(self):
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos(dias=[]))
        self.assertContains(resp, "Selecciona al menos un día.")
        self.assertFalse(DisponibilidadProfesional.objects.exists())

    def test_si_un_dia_se_cruza_no_guarda_ninguno(self):
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=2, hora_inicio=time(10), hora_fin=time(11)
        )
        self.client.login(username="prof1", password="pass12345")
        resp = self.client.post(self.url, self._datos(dias=["0", "2"]))
        self.assertContains(resp, "se cruza con otro que ya registraste para: Miércoles")
        self.assertEqual(DisponibilidadProfesional.objects.count(), 1)

    def test_bloques_divide_el_horario(self):
        disp = DisponibilidadProfesional(
            profesional=self.profesional, dia_semana=0,
            hora_inicio=time(9), hora_fin=time(11), duracion_minutos=45,
        )
        self.assertEqual(disp.bloques(), [time(9, 0), time(9, 45)])


class CalendarioProfesionalTests(TestCase):
    def setUp(self):
        from datetime import date, datetime
        from unittest import mock

        from django.utils import timezone

        # Reloj fijo (1 de diciembre de 2026) para que las fechas de prueba sigan siendo futuras.
        reloj = mock.patch(
            "django.utils.timezone.now",
            return_value=timezone.make_aware(datetime(2026, 12, 1, 8, 0)),
        )
        reloj.start()
        self.addCleanup(reloj.stop)

        from applications.usuarios.models import AreaAtencion

        from .models import AsignacionProfesional, Atencion, Beneficiario, SolicitudAtencion

        rol = Rol.objects.create(nombre_rol="Profesional", descripcion="")
        self.profesional = crear_profesional(rol, 1)
        self.otro = crear_profesional(rol, 2)
        area = AreaAtencion.objects.create(nombre_area="Psicología", descripcion="")
        self.beneficiario = Beneficiario.objects.create(
            nombres="Bene", apellidos="Ficiario", rut="22.222.222-2",
            tipo_beneficiario="Titular", vinculo_funcionario="Titular",
        )

        def nueva_atencion(profesional, dia, hora, tipo):
            solicitud = SolicitudAtencion.objects.create(
                solicitante=profesional, beneficiario=self.beneficiario, area=area,
                motivo_consulta="Motivo", antecedentes="",
                fecha_hora_recepcion=timezone.make_aware(datetime(2026, 12, 1, 9, 0)),
                estado_actual="Asignada",
            )
            AsignacionProfesional.objects.create(
                solicitud=solicitud, profesional=profesional, asignador=profesional,
                fecha_asignacion=date(2026, 12, 1), estado_asignacion="Asignada",
            )
            return Atencion.objects.create(
                solicitud=solicitud, profesional=profesional, beneficiario=self.beneficiario,
                fecha_atencion=dia, hora_atencion=hora, tipo_atencion=tipo,
            )

        nueva_atencion(self.profesional, date(2026, 12, 9), time(10, 0), "Entrevista inicial")
        nueva_atencion(self.otro, date(2026, 12, 15), time(11, 0), "Atencion de otro profesional")
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=2, hora_inicio=time(9), hora_fin=time(12)
        )
        self.url = reverse("solicitudes:mi_disponibilidad")
        self.client.login(username="prof1", password="pass12345")

    def test_muestra_el_mes_solicitado(self):
        resp = self.client.get(self.url, {"mes": "2026-12"})
        self.assertContains(resp, "Diciembre 2026")
        self.assertContains(resp, "?mes=2026-11")
        self.assertContains(resp, "?mes=2027-01")

    def test_marca_con_punto_los_dias_con_atenciones(self):
        resp = self.client.get(self.url, {"mes": "2026-12"})
        semanas = resp.context["semanas"]
        dias = {d["fecha"].day: d for semana in semanas for d in semana if d["en_mes"]}
        self.assertEqual(dias[9]["citas"], 1)
        self.assertEqual(dias[15]["citas"], 0)
        self.assertContains(resp, 'class="pf-punto"', count=1)

    def test_marca_los_dias_con_disponibilidad(self):
        resp = self.client.get(self.url, {"mes": "2026-12"})
        dias = {d["fecha"].day: d for semana in resp.context["semanas"] for d in semana if d["en_mes"]}
        self.assertTrue(dias[9]["disponible"])
        self.assertFalse(dias[10]["disponible"])

    def test_resumen_del_dia_muestra_paciente_y_horas_libres(self):
        resp = self.client.get(self.url, {"dia": "2026-12-09"})
        self.assertContains(resp, "Miércoles 9 de diciembre")
        self.assertContains(resp, "Bene Ficiario")
        self.assertContains(resp, "Entrevista inicial")
        self.assertContains(resp, '<li class="libre"><span class="hora">09:00</span>', html=False)
        self.assertContains(resp, '<li class="libre"><span class="hora">11:00</span>', html=False)
        self.assertContains(resp, '<li class="ocupada">', count=1, html=False)
        self.assertEqual(resp.context["total_citas"], 1)
        self.assertEqual(resp.context["total_libres"], 2)
        self.assertContains(resp, "Atiendes de 09:00 a 12:00")

    def test_resumen_enlaza_a_la_solicitud(self):
        resp = self.client.get(self.url, {"dia": "2026-12-09"})
        solicitud = resp.context["resumen"][0]["citas"][0].solicitud
        self.assertContains(resp, reverse("solicitudes:detalle_solicitud", args=[solicitud.id_solicitud]))

    def test_no_muestra_atenciones_de_otro_profesional(self):
        resp = self.client.get(self.url, {"dia": "2026-12-15"})
        self.assertNotContains(resp, "Atencion de otro profesional")
        self.assertContains(resp, "No atiendes este día y no tienes citas.")

    def test_resumen_de_la_semana(self):
        resp = self.client.get(self.url, {"dia": "2026-12-09", "vista": "semana"})
        self.assertEqual(resp.context["vista"], "semana")
        self.assertEqual(len(resp.context["resumen"]), 7)
        self.assertContains(resp, "Semana del 7 de diciembre al 13 de diciembre")
        self.assertContains(resp, 'class="pf-cita-chip"', count=1)
        self.assertNotContains(resp, "Atencion de otro profesional")
        self.assertContains(resp, "No atiendes")

    def test_por_defecto_muestra_el_dia_de_hoy(self):
        # Con horario el mismo día de hoy (martes 1 de diciembre), se abre hoy.
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=1, hora_inicio=time(9, 0), hora_fin=time(10, 0),
        )
        resp = self.client.get(self.url)
        self.assertEqual(resp.context["vista"], "dia")
        self.assertEqual(resp.context["dia_seleccionado"], resp.context["hoy"])

    def test_lista_los_horarios_guardados(self):
        resp = self.client.get(self.url)
        self.assertContains(resp, "Tus horarios")
        self.assertContains(resp, "09:00 – 12:00")
        self.assertContains(resp, "citas de 1 hora")

    def test_mes_invalido_usa_el_mes_actual(self):
        resp = self.client.get(self.url, {"mes": "hola"})
        self.assertEqual(resp.status_code, 200)


class TramosLibresTests(CalendarioProfesionalTests):
    """Las horas libres seguidas se muestran juntas para que el día se lea fácil."""

    def test_horas_libres_seguidas_se_juntan(self):
        DisponibilidadProfesional.objects.create(
            profesional=self.profesional, dia_semana=4,
            hora_inicio=time(10, 0), hora_fin=time(18, 0), duracion_minutos=60,
        )
        resp = self.client.get(self.url, {"dia": "2026-12-11"})
        self.assertContains(resp, "Libre hasta las 18:00 · 8 espacios")
        self.assertContains(resp, '<li class="libre">', count=1, html=False)

    def test_una_cita_divide_los_tramos_libres(self):
        resp = self.client.get(self.url, {"dia": "2026-12-09"})
        self.assertContains(resp, '<li class="libre">', count=2, html=False)
        self.assertContains(resp, '<li class="ocupada">', count=1, html=False)


class HorasPasadasTests(CalendarioProfesionalTests):
    """Las horas que ya pasaron no se muestran ni se cuentan como libres."""

    def test_dia_pasado_no_tiene_horas_libres(self):
        from datetime import datetime
        from unittest import mock

        from django.utils import timezone

        with mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(datetime(2026, 12, 10, 8, 0))):
            resp = self.client.get(self.url, {"dia": "2026-12-09"})
        self.assertNotContains(resp, '<li class="libre">', html=False)
        self.assertEqual(resp.context["total_libres"], 0)
        self.assertContains(resp, '<li class="ocupada">', count=1, html=False)

    def test_semana_no_cuenta_dias_pasados(self):
        from datetime import datetime
        from unittest import mock

        from django.utils import timezone

        with mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(datetime(2026, 12, 10, 8, 0))):
            resp = self.client.get(self.url, {"dia": "2026-12-09", "vista": "semana"})
        miercoles = resp.context["resumen"][2]
        self.assertTrue(miercoles["pasado"])
        self.assertEqual(miercoles["libres"], 0)



class DiaPorDefectoTests(CalendarioProfesionalTests):
    def test_sin_dia_abre_el_proximo_dia_que_atiende(self):
        from datetime import date, datetime
        from unittest import mock

        from django.utils import timezone

        # Sábado 5 de diciembre: el profesional de prueba atiende los miércoles.
        with mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(datetime(2026, 12, 5, 8, 0))):
            resp = self.client.get(self.url)
        self.assertEqual(resp.context["dia_seleccionado"].weekday(), 2)
        self.assertGreater(resp.context["dia_seleccionado"], date(2026, 12, 5))
