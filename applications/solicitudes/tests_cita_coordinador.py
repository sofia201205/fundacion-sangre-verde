from datetime import time

from django.contrib.auth.models import User
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Rol
from applications.usuarios.views import _sincronizar_rol

from .models import Solicitud
from .tests_reserva import ReservaBase, crear_usuario


class CoordinadorVeLaCitaTests(ReservaBase):
    """Issue #113: el panel del coordinador mostraba siempre "Sin cita registrada".

    Se prueba con un coordinador de área normal (no superusuario), con los permisos
    que recibe al crearse su cuenta (_sincronizar_rol)."""

    def setUp(self):
        super().setUp()
        self.rol_coord = Rol.objects.create(nombre_rol="Coordinador de área", descripcion="")
        self.coordinador = self._crear_coordinador(5, "coord@example.com", self.area)
        self.url_lista = reverse("solicitudes:coordinador_lista")
        self.url_detalle = reverse("solicitudes:solicitud_detalle", args=[self.solicitud.pk])
        self.client.login(username="coord", password="pass12345")

    def _crear_coordinador(self, n, correo, area, username="coord"):
        usuario = crear_usuario(self.rol_coord, n, correo)
        cuenta = User.objects.create_user(username=username, email=correo, password="pass12345")
        _sincronizar_rol(usuario, cuenta, area)
        return cuenta

    def test_el_coordinador_tiene_solo_los_permisos_de_su_rol(self):
        self.assertFalse(self.coordinador.is_superuser)
        self.assertFalse(self.coordinador.is_staff)
        self.assertTrue(self.coordinador.has_perm("solicitudes.view_solicitud"))
        self.assertTrue(self.coordinador.has_perm("solicitudes.change_solicitud"))

    def test_lista_muestra_la_cita_agendada(self):
        self.asignar()
        self.atencion(hora=time(11))
        resp = self.client.get(self.url_lista)
        self.assertContains(resp, "14/12/2026")
        self.assertContains(resp, "11:00")
        self.assertContains(resp, "agendada")

    def test_detalle_muestra_la_cita_agendada(self):
        self.asignar()
        self.atencion(hora=time(11))
        resp = self.client.get(self.url_detalle)
        self.assertContains(resp, "14/12/2026")
        self.assertNotContains(resp, "Sin cita registrada")

    def test_sin_reserva_dice_sin_cita(self):
        self.assertContains(self.client.get(self.url_lista), "Sin cita registrada")

    def test_coordinador_de_otra_area_no_ve_la_solicitud_ni_su_cita(self):
        self.asignar()
        self.atencion(hora=time(11))
        otra_area = AreaAtencion.objects.create(nombre_area="Asesoría jurídica", descripcion="")
        self._crear_coordinador(6, "coord2@example.com", otra_area, username="coord2")
        self.client.login(username="coord2", password="pass12345")
        resp = self.client.get(self.url_lista)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, "14/12/2026")
        self.assertEqual(self.client.get(self.url_detalle).status_code, 404)

    def test_profesional_no_entra_al_panel_del_coordinador(self):
        self.asignar()
        User.objects.create_user(username="prof", email="prof@example.com", password="pass12345")
        self.client.login(username="prof", password="pass12345")
        self.assertEqual(self.client.get(self.url_lista).status_code, 403)
        self.assertEqual(self.client.get(self.url_detalle).status_code, 403)
