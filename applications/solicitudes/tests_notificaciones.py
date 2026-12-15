from unittest.mock import patch

from django.core import mail
from django.test import TestCase, override_settings

from applications.usuarios.models import Rol, AreaAtencion

from .models import Solicitud
from .notificaciones import enviar_correo_cambio_estado
from .tests_reserva import crear_usuario


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
)
class NotificacionesCorreoTests(TestCase):

    def setUp(self):
        rol = Rol.objects.create(
            nombre_rol="Solicitante",
            descripcion="",
        )

        self.area = AreaAtencion.objects.create(
            nombre_area="Psicología",
            descripcion="",
        )

        self.solicitante = crear_usuario(
            rol, 1, "solicitante@example.com"
        )

        self.solicitud = Solicitud.objects.create(
            solicitante=self.solicitante,
            area=self.area,
            beneficiario="Beneficiario Confidencial",
            motivo="Motivo privado de prueba",
            antecedentes="Antecedentes privados",
            estado="recibida",
        )

    def enviar(self, estado):
        self.solicitud.estado = estado
        self.solicitud.save(update_fields=["estado"])

        with self.captureOnCommitCallbacks(execute=True):
            enviar_correo_cambio_estado(self.solicitud)

    def test_correo_solicitud_aprobada(self):
        self.enviar("aprobada")

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Aprobada", mail.outbox[0].body)

    def test_correo_solicitud_rechazada(self):
        self.enviar("rechazada")

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Rechazada", mail.outbox[0].body)

    def test_correo_solicitud_revisada(self):
        self.enviar("revisada")

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Revisada", mail.outbox[0].body)

    def test_correo_solicitud_recibida(self):
        self.solicitud.estado = "revisada"
        self.solicitud.save(update_fields=["estado"])

        self.enviar("recibida")

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Recibida", mail.outbox[0].body)

    def test_destinatario_correcto(self):
        self.enviar("aprobada")

        self.assertEqual(
            mail.outbox[0].to,
            [self.solicitante.correo],
        )

    def test_numero_solicitud_en_correo(self):
        self.enviar("aprobada")

        self.assertIn(
            str(self.solicitud.pk),
            mail.outbox[0].subject,
        )

    def test_proteccion_datos_confidenciales(self):
        self.enviar("aprobada")

        correo = mail.outbox[0]
        contenido = correo.subject + correo.body

        self.assertNotIn(
            self.solicitud.beneficiario, contenido
        )
        self.assertNotIn(
            self.solicitud.motivo, contenido
        )
        self.assertNotIn(
            self.solicitud.antecedentes, contenido
        )

    def test_no_enviar_sin_correo(self):
        self.solicitante.correo = ""

        with self.captureOnCommitCallbacks(execute=True):
            enviar_correo_cambio_estado(self.solicitud)

        self.assertEqual(len(mail.outbox), 0)

    def test_envio_despues_de_confirmar_transaccion(self):
        with self.captureOnCommitCallbacks(
            execute=True
        ) as callbacks:
            enviar_correo_cambio_estado(self.solicitud)
            self.assertEqual(len(mail.outbox), 0)

        self.assertEqual(len(callbacks), 1)
        self.assertEqual(len(mail.outbox), 1)

@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
)
class IntegracionNotificacionesTests(TestCase):

    def setUp(self):
        from django.contrib.auth.models import User
        from django.urls import reverse
        from applications.usuarios.views import _sincronizar_rol

        rol_sol = Rol.objects.create(
            nombre_rol="Solicitante",
            descripcion="",
        )

        rol_coord = Rol.objects.create(
            nombre_rol="Coordinador de área",
            descripcion="",
        )

        self.area = AreaAtencion.objects.create(
            nombre_area="Psicología",
            descripcion="",
        )

        self.solicitante = crear_usuario(
            rol_sol, 1, "solicitante@example.com"
        )

        coordinador = crear_usuario(
            rol_coord, 5, "coordinador@example.com"
        )

        cuenta = User.objects.create_user(
            username="coordinador",
            email="coordinador@example.com",
        )

        _sincronizar_rol(coordinador, cuenta, self.area)

        self.client.force_login(cuenta)

        self.solicitud = Solicitud.objects.create(
            solicitante=self.solicitante,
            area=self.area,
            beneficiario="Beneficiario Prueba",
            motivo="Motivo privado",
            antecedentes="Antecedentes privados",
            estado="recibida",
        )

        self.url_revision = reverse(
            "solicitudes:registrar_revision",
            args=[self.solicitud.pk],
        )

        self.url_estado = reverse(
            "solicitudes:actualizar_estado",
            args=[self.solicitud.pk],
        )

    def revisar(self, resultado):
        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.client.post(
                self.url_revision,
                {
                    "resultado": resultado,
                    "observaciones": "Observación privada",
                },
            )

        self.assertEqual(respuesta.status_code, 302)
        self.solicitud.refresh_from_db()

    def test_aprobacion_envia_correo(self):
        self.revisar("aprobada")

        self.assertEqual(self.solicitud.estado, "aprobada")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Aprobada", mail.outbox[0].body)
        self.assertEqual(
            mail.outbox[0].to,
            [self.solicitante.correo],
        )

    def test_rechazo_envia_correo(self):
        self.revisar("rechazada")

        self.assertEqual(self.solicitud.estado, "rechazada")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Rechazada", mail.outbox[0].body)
        self.assertNotIn(
            "Observación privada", mail.outbox[0].body
        )

    def test_actualizacion_estado_envia_correo(self):
        self.revisar("aprobada")
        mail.outbox.clear()

        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.client.post(
                self.url_estado,
                {"estado": "revisada"},
            )

        self.assertEqual(respuesta.status_code, 302)
        self.solicitud.refresh_from_db()

        self.assertEqual(self.solicitud.estado, "revisada")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Revisada", mail.outbox[0].body)

    def test_no_duplica_correo_mismo_estado(self):
        self.revisar("aprobada")
        self.revisar("aprobada")

        self.assertEqual(len(mail.outbox), 1)

    def test_conserva_notificacion_interna(self):
        from .models import NotificacionSolicitud

        self.revisar("aprobada")

        self.assertTrue(
            NotificacionSolicitud.objects.filter(
                solicitud=self.solicitud,
                destinatario=self.solicitante,
                estado="aprobada",
            ).exists()
        )

        self.assertEqual(len(mail.outbox), 1)


    def test_fallo_correo_conserva_revision(self):
        from .models import NotificacionSolicitud

        with patch(
            "django.core.mail.backends.locmem.EmailBackend.send_messages",
            side_effect=ConnectionError("Fallo simulado de correo"),
        ) as envio:
            with self.assertLogs(level="ERROR"):
                self.revisar("aprobada")

        envio.assert_called_once()
        self.solicitud.refresh_from_db()

        self.assertEqual(self.solicitud.estado, "aprobada")

        self.assertTrue(
            NotificacionSolicitud.objects.filter(
                solicitud=self.solicitud,
                destinatario=self.solicitante,
                estado="aprobada",
            ).exists()
        )

        self.assertEqual(len(mail.outbox), 0)