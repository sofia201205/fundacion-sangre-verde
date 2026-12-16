from datetime import timedelta
from unittest.mock import patch
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone
from django.urls import reverse
from applications.donaciones.models import (
    AportanteMensual,
    ConfiguracionAportes,
    RecordatorioAporte,
)
from applications.donaciones.views import ejecutar_envio_recordatorios_mensuales


class RecordatorioRecuperacionTests(TestCase):
    def setUp(self):
        self.config = ConfiguracionAportes.objects.create(
            titular="Fundación Familias Verdes Unidas",
            rut="65.235.791-1",
            banco="Banco Estado",
            tipo_cuenta="Chequera Electrónica",
            numero_cuenta="37771102426",
            correo_contacto="sangreverdecl@gmail.com",
        )

        self.aportante = AportanteMensual.objects.create(
            nombres="Juan Pérez",
            correo="juan@example.com",
            estado=True,
        )

    def test_recupera_recordatorio_pendiente_mayor_a_10_minutos(self):
        ahora = timezone.now()
        antiguo = RecordatorioAporte.objects.create(
            aportante=self.aportante,
            mensaje="Mensaje colgado",
            estado="Pendiente",
        )
        # Simular que quedó colgado hace 11 minutos
        RecordatorioAporte.objects.filter(pk=antiguo.pk).update(
            fecha_envio=ahora - timedelta(minutes=11)
        )

        enviados = ejecutar_envio_recordatorios_mensuales()

        antiguo.refresh_from_db()
        self.assertEqual(antiguo.estado, "Fallido")
        self.assertEqual(enviados, 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            RecordatorioAporte.objects.filter(
                aportante=self.aportante, estado="Enviado"
            ).count(),
            1,
        )

    def test_no_duplica_si_pendiente_tiene_menos_de_10_minutos(self):
        ahora = timezone.now()
        en_curso = RecordatorioAporte.objects.create(
            aportante=self.aportante,
            mensaje="Mensaje en curso",
            estado="Pendiente",
        )
        # Simular que lleva 5 minutos en curso (aún dentro de la ventana de 10 min)
        RecordatorioAporte.objects.filter(pk=en_curso.pk).update(
            fecha_envio=ahora - timedelta(minutes=5)
        )

        enviados = ejecutar_envio_recordatorios_mensuales()

        en_curso.refresh_from_db()
        self.assertEqual(en_curso.estado, "Pendiente")
        self.assertEqual(enviados, 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_worker_lento_no_marca_como_enviado_si_ya_expiro_el_limite(self):
        def simular_envio_lento(*args, **kwargs):
            # Mientras este envío ocurre, otro proceso detecta >10 min y lo marca Fallido
            RecordatorioAporte.objects.filter(
                aportante=self.aportante, estado="Pendiente"
            ).update(estado="Fallido")
            return 1

        with patch(
            "applications.donaciones.views.send_mail",
            side_effect=simular_envio_lento,
        ):
            enviados = ejecutar_envio_recordatorios_mensuales()

        self.assertEqual(enviados, 0)
        self.assertEqual(
            RecordatorioAporte.objects.filter(
                aportante=self.aportante, estado="Enviado"
            ).count(),
            0,
        )

class AportesYRecordatoriosTests(TestCase):
    def setUp(self):
        self.aportante = AportanteMensual.objects.create(
            nombres="Camila",
            apellidos="Rojas",
            correo="camila@test.cl",
            acepta_datos=True,
            estado=True,
        )

    def test_rechaza_correo_con_formato_invalido(self):
        resp = self.client.post(reverse("registrar_aportante_mensual"), {
            "nombres": "Pedro",
            "apellidos": "Gómez",
            "correo": "correo-sin-arroba",
            "acepta_datos": "on",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(AportanteMensual.objects.filter(correo="correo-sin-arroba").exists())

    def test_no_envia_recordatorios_si_no_hay_configuracion_oficial(self):
        ConfiguracionAportes.objects.all().delete()
        mail.outbox.clear()

        enviados = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados, 0)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(RecordatorioAporte.objects.count(), 0)

    def test_no_envia_recordatorios_ni_muestra_datos_si_configuracion_esta_incompleta(self):
        ConfiguracionAportes.objects.create(
            titular="Fundación Sangre Verde",
            rut="   ",
            banco="BancoEstado",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="",
            correo_contacto="aportes@sangreverde.cl",
        )
        mail.outbox.clear()

        enviados = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados, 0)
        self.assertEqual(len(mail.outbox), 0)
        self.assertIsNone(ConfiguracionAportes.obtener_vigente_valida())

    def test_evita_duplicados_si_hay_envio_pendiente_en_curso(self):
        ConfiguracionAportes.objects.create(
            titular="Fundación Sangre Verde",
            rut="65.123.456-7",
            banco="BancoEstado",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="987654321",
            correo_contacto="aportes@sangreverde.cl",
        )
        RecordatorioAporte.objects.create(
            aportante=self.aportante,
            mensaje="En proceso",
            estado="Pendiente",
        )
        mail.outbox.clear()

        enviados = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados, 0)
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(SITE_URL="https://sangreverde.cl")
    def test_envia_recordatorio_con_dominio_configurado_y_evita_duplicado_mensual(self):
        ConfiguracionAportes.objects.create(
            titular="Fundación Sangre Verde",
            rut="65.123.456-7",
            banco="BancoEstado",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="987654321",
            correo_contacto="aportes@sangreverde.cl",
        )
        mail.outbox.clear()

        # Primer envío del mes: debe enviarse y usar SITE_URL
        enviados_1 = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados_1, 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("https://sangreverde.cl", mail.outbox[0].body)
        self.assertIn("987654321", mail.outbox[0].body)
        self.assertEqual(RecordatorioAporte.objects.filter(estado="Enviado").count(), 1)

        # Segundo envío en el mismo mes: debe omitirse para no duplicar
        enviados_2 = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados_2, 0)
        self.assertEqual(len(mail.outbox), 1)

    @patch("applications.donaciones.views.send_mail", side_effect=Exception("Error SMTP"))
    def test_registra_fallido_si_send_mail_lanza_error(self, mock_send):
        ConfiguracionAportes.objects.create(
            titular="Fundación Sangre Verde",
            rut="65.123.456-7",
            banco="BancoEstado",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="987654321",
            correo_contacto="aportes@sangreverde.cl",
        )

        enviados = ejecutar_envio_recordatorios_mensuales()
        self.assertEqual(enviados, 0)
        registro = RecordatorioAporte.objects.get(aportante=self.aportante)
        self.assertEqual(registro.estado, "Fallido")

