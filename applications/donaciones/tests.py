from unittest.mock import patch
from django.test import TestCase, override_settings
from django.urls import reverse
from django.core import mail
from .models import AportanteMensual, RecordatorioAporte, ConfiguracionAportes
from .views import ejecutar_envio_recordatorios_mensuales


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

