from datetime import date, datetime, time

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


class NavegacionSolicitudesAtencionesTests(TestCase):
    """Navegación entre solicitudes asignadas, detalle, atenciones y calendario."""

    def setUp(self):
        rol = Rol.objects.create(nombre_rol="Profesional", descripcion="")
        self.profesional = crear_profesional(rol, 1)
        area = AreaAtencion.objects.create(nombre_area="Psicología", descripcion="")
        beneficiario = Beneficiario.objects.create(
            nombres="Bene", apellidos="Ficiario", rut="22.222.222-2",
            tipo_beneficiario="Titular", vinculo_funcionario="Titular",
        )
        self.solicitud = SolicitudAtencion.objects.create(
            solicitante=self.profesional, beneficiario=beneficiario, area=area,
            motivo_consulta="Motivo", antecedentes="",
            fecha_hora_recepcion=timezone.make_aware(datetime(2026, 12, 1, 9, 0)),
            estado_actual="Asignada",
        )
        self.asignacion = AsignacionProfesional.objects.create(
            solicitud=self.solicitud, profesional=self.profesional,
            asignador=self.profesional, fecha_asignacion=date(2026, 12, 1),
            estado_asignacion="Asignada",
        )
        self.beneficiario = beneficiario
        self.url_detalle = reverse(
            "solicitudes:detalle_solicitud", args=[self.solicitud.id_solicitud]
        )
        self.client.login(username="nav1", password="pass12345")

    def _crear_atencion(self, activa=True):
        return Atencion.objects.create(
            solicitud=self.solicitud, profesional=self.profesional,
            beneficiario=self.beneficiario, fecha_atencion=date(2026, 12, 9),
            hora_atencion=time(10, 0), tipo_atencion="Entrevista inicial", activa=activa,
        )

    def test_detalle_sin_atencion_ofrece_registrar(self):
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Pendiente")
        self.assertContains(
            resp, reverse("solicitudes:registrar_atencion", args=[self.solicitud.id_solicitud])
        )
        self.assertContains(resp, reverse("solicitudes:historial_atenciones"))

    def test_detalle_con_atencion_muestra_registro_y_lleva_al_historial(self):
        atencion = self._crear_atencion()
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "Atendida")
        self.assertContains(resp, "Entrevista inicial")
        self.assertContains(resp, "Ver en atenciones realizadas")
        # La corrección se hace desde Atenciones realizadas (RF16), no desde el detalle.
        self.assertNotContains(
            resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        )
        self.assertNotContains(
            resp, reverse("solicitudes:registrar_atencion", args=[self.solicitud.id_solicitud])
        )

    def test_detalle_con_asignacion_cerrada_no_ofrece_acciones(self):
        self._crear_atencion()
        self.asignacion.estado_asignacion = "Finalizada"
        self.asignacion.save()
        resp = self.client.get(self.url_detalle)
        self.assertNotContains(resp, "Editar atención")
        self.assertNotContains(resp, "Registrar atención")

    def test_historial_enlaza_al_detalle_de_la_solicitud(self):
        self._crear_atencion()
        resp = self.client.get(reverse("solicitudes:historial_atenciones"))
        self.assertContains(resp, f'href="{self.url_detalle}"')

    def test_editar_atencion_enlaza_a_la_solicitud(self):
        atencion = self._crear_atencion()
        resp = self.client.get(
            reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        )
        self.assertContains(resp, f'href="{self.url_detalle}"')

    def test_calendario_enlaza_a_la_solicitud(self):
        self._crear_atencion()
        resp = self.client.get(
            reverse("solicitudes:mi_disponibilidad"), {"mes": "2026-12", "dia": "2026-12-09"}
        )
        self.assertContains(resp, f'href="{self.url_detalle}"')


class ListaPendientesAtendidasTests(NavegacionSolicitudesAtencionesTests):
    """La lista separa solicitudes pendientes y atendidas, sin mostrar el motivo."""

    def setUp(self):
        super().setUp()
        self.url_lista = reverse("solicitudes:solicitudes_asignadas")

    def test_sin_atencion_aparece_en_pendientes_con_registrar(self):
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["pendientes"]), 1)
        self.assertEqual(len(resp.context["atendidas"]), 0)
        self.assertContains(
            resp, reverse("solicitudes:registrar_atencion", args=[self.solicitud.id_solicitud])
        )

    def test_con_atencion_aparece_en_atendidas_solo_con_ver_detalle(self):
        atencion = self._crear_atencion()
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["pendientes"]), 0)
        self.assertEqual(len(resp.context["atendidas"]), 1)
        self.assertContains(resp, self.url_detalle)
        self.assertNotContains(
            resp, reverse("solicitudes:editar_atencion", args=[atencion.id_atencion])
        )

    def test_atencion_anulada_vuelve_a_pendientes(self):
        self._crear_atencion(activa=False)
        resp = self.client.get(self.url_lista)
        self.assertEqual(len(resp.context["pendientes"]), 1)

    def test_lista_no_muestra_el_motivo_de_consulta(self):
        self.solicitud.motivo_consulta = "Texto sensible del motivo"
        self.solicitud.save()
        resp = self.client.get(self.url_lista)
        self.assertNotContains(resp, "Texto sensible del motivo")


class HistorialAtencionesTests(NavegacionSolicitudesAtencionesTests):
    """El historial separa las atenciones activas de las anuladas."""

    def test_anuladas_van_aparte_y_sin_acciones(self):
        activa = self._crear_atencion()
        activa.activa = False
        activa.save()
        nueva = Atencion.objects.create(
            solicitud=self.solicitud, profesional=self.profesional,
            beneficiario=self.beneficiario, fecha_atencion=date(2026, 12, 10),
            hora_atencion=time(11, 0), tipo_atencion="Sesión de seguimiento",
        )
        resp = self.client.get(reverse("solicitudes:historial_atenciones"))
        self.assertEqual(len(resp.context["activas"]), 1)
        self.assertEqual(len(resp.context["anuladas"]), 1)
        self.assertContains(resp, "Ver atenciones anuladas (1)")
        self.assertContains(resp, reverse("solicitudes:editar_atencion", args=[nueva.id_atencion]))
        self.assertNotContains(resp, reverse("solicitudes:editar_atencion", args=[activa.id_atencion]))

    def test_editar_tiene_un_solo_boton_anular(self):
        atencion = self._crear_atencion()
        resp = self.client.get(reverse("solicitudes:editar_atencion", args=[atencion.id_atencion]))
        self.assertContains(resp, ">Anular atención</button>", count=1)
