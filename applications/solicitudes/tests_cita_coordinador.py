from datetime import time

from django.contrib.auth.models import User
from django.urls import reverse

from .tests_reserva import ReservaBase


class CoordinadorVeLaCitaTests(ReservaBase):
    """Issue #113: el panel del coordinador mostraba siempre "Sin cita registrada"."""

    def setUp(self):
        super().setUp()
        User.objects.create_superuser(username="coord", email="coord@example.com", password="pass12345")
        self.client.login(username="coord", password="pass12345")

    def test_lista_muestra_la_cita_agendada(self):
        self.asignar()
        self.atencion(hora=time(11))
        resp = self.client.get(reverse("solicitudes:coordinador_lista"))
        self.assertContains(resp, "14/12/2026")
        self.assertContains(resp, "11:00")
        self.assertContains(resp, "agendada")

    def test_detalle_muestra_la_cita_agendada(self):
        self.asignar()
        self.atencion(hora=time(11))
        resp = self.client.get(reverse("solicitudes:solicitud_detalle", args=[self.solicitud.pk]))
        self.assertContains(resp, "14/12/2026")
        self.assertNotContains(resp, "Sin cita registrada")

    def test_sin_reserva_dice_sin_cita(self):
        resp = self.client.get(reverse("solicitudes:coordinador_lista"))
        self.assertContains(resp, "Sin cita registrada")
