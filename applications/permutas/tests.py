import threading
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.messages import get_messages
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections
from django.test import RequestFactory, TestCase, TransactionTestCase
from django.urls import reverse
from applications.donaciones.models import ConfiguracionAportes
from applications.permutas.models import CoincidenciaPermuta, DocumentoPermuta, SolicitudPermuta
from applications.permutas.views import aprobar_solicitud_permuta, revisar_permutas_admin

User = get_user_model()

class PermutasSeguridadYFlujoTests(TestCase):
    def setUp(self):
        self.user_normal = User.objects.create_user(
            username="funcionario1",
            email="func1@test.cl",
            password="Password123!",
            first_name="Juan",
            last_name="Pérez",
        )
        self.user_contraparte = User.objects.create_user(
            username="funcionario2",
            email="func2@test.cl",
            password="Password123!",
            first_name="María",
            last_name="López",
        )
        self.staff_sin_permiso = User.objects.create_user(
            username="staff_raso",
            email="staff@test.cl",
            password="Password123!",
            is_staff=True,
            is_superuser=False,
        )
        self.admin_user = User.objects.create_user(
            username="revisor_permutas",
            email="revisor@test.cl",
            password="Password123!",
            is_staff=True,
            is_superuser=False,
        )

        permisos_staff_raso = Permission.objects.filter(
            codename__in=["add_solicitudpermuta", "change_solicitudpermuta", "view_solicitudpermuta"],
            content_type__app_label="permutas",
        )
        self.staff_sin_permiso.user_permissions.add(*permisos_staff_raso)

        permisos_admin = Permission.objects.filter(
            codename__in=[
                "revisar_permuta",
                "add_solicitudpermuta",
                "change_solicitudpermuta",
                "view_solicitudpermuta",
            ],
            content_type__app_label="permutas",
        )
        self.admin_user.user_permissions.add(*permisos_admin)

        self.permuta1 = SolicitudPermuta.objects.create(
            solicitante=self.user_normal,
            ciudad_origen="La Serena",
            ciudad_destino="Santiago",
            grado="Carabinero",
            estado="pendiente",
        )
        archivo_prueba = SimpleUploadedFile(
            "ticar.pdf",
            b"%PDF-1.4 contenido prueba",
            content_type="application/pdf",
        )
        self.documento = DocumentoPermuta.objects.create(
            permuta=self.permuta1,
            archivo=archivo_prueba,
        )

    def tearDown(self):
        if self.documento.archivo:
            self.documento.archivo.delete(save=False)

    def test_permisos_revisar_permutas_y_descargar_credencial(self):
        self.client.force_login(self.user_normal)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 403)
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 403)

        self.client.force_login(self.staff_sin_permiso)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("revisar_permutas_admin"),
                {"permuta_id": self.permuta1.id, "accion": "aprobar"},
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 403)

        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 200)
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 200)

        self.assertIn("credenciales_privadas", self.documento.archivo.path)
        resp_url_publica = self.client.get(f"/media/{self.documento.archivo.name}")
        self.assertEqual(resp_url_publica.status_code, 404)

    def test_rechaza_archivo_ticar_con_extension_o_contenido_invalido(self):
        self.client.force_login(self.user_normal)
        archivo_falso = SimpleUploadedFile(
            "virus.pdf",
            b"MZ contenido ejecutable falso",
            content_type="application/pdf",
        )
        resp = self.client.post(
            reverse("crear_solicitud_permuta"),
            {
                "ciudad_origen": "Coquimbo",
                "ciudad_destino": "Valparaíso",
                "grado": "Cabo Primero",
                "credencial_ticar": archivo_falso,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(SolicitudPermuta.objects.filter(ciudad_origen="Coquimbo").exists())

    def test_rechazo_exige_motivo_en_vista_y_modelo(self):
        self.client.force_login(self.admin_user)
        self.client.post(
            reverse("revisar_permutas_admin"),
            {
                "permuta_id": self.permuta1.id,
                "accion": "rechazar",
                "motivo": "   ",
            },
        )
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "pendiente")

        self.permuta1.estado = "rechazada"
        self.permuta1.motivo_rechazo = ""
        with self.assertRaises(ValidationError):
            self.permuta1.full_clean()

    def test_evitar_aprobacion_y_correos_duplicados(self):
        factory = RequestFactory()
        mail.outbox.clear()

        def enviar_post():
            req = factory.post(
                reverse("revisar_permutas_admin"),
                {
                    "permuta_id": self.permuta1.id,
                    "accion": "aprobar",
                },
            )
            req.user = self.admin_user
            setattr(req, "session", "session")
            setattr(req, "_messages", FallbackStorage(req))
            return revisar_permutas_admin(req)

        with self.captureOnCommitCallbacks(execute=True):
            enviar_post()
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "aprobada")
        self.assertEqual(len(mail.outbox), 1)

        with self.captureOnCommitCallbacks(execute=True):
            enviar_post()
        self.assertEqual(len(mail.outbox), 1)

        permuta2 = SolicitudPermuta.objects.create(
            solicitante=self.user_contraparte,
            ciudad_origen="Santiago",
            ciudad_destino="La Serena",
            grado="Carabinero",
            estado="aprobada",
        )
        CoincidenciaPermuta.objects.create(permuta_1=self.permuta1, permuta_2=permuta2)

        permuta2.estado = "rechazada"
        permuta2.motivo_rechazo = "Documentación vencida"
        permuta2.save()

        self.client.force_login(self.user_normal)
        resp = self.client.get(reverse("lista_permutas"))
        self.assertEqual(len(resp.context["permutas_compatibles"]), 0)

    def test_no_reporta_envio_exitoso_si_falla_correo_al_aprobar(self):
        self.client.force_login(self.admin_user)
        with patch("applications.permutas.views.send_mail", side_effect=Exception("Error SMTP")):
            with self.captureOnCommitCallbacks(execute=True):
                resp = self.client.post(
                    reverse("revisar_permutas_admin"),
                    {"permuta_id": self.permuta1.id, "accion": "aprobar"},
                    follow=True,
                )

        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "aprobada")
        mensajes = [str(m) for m in get_messages(resp.wsgi_request)]
        self.assertTrue(any("falló el envío del correo" in m for m in mensajes))

    def test_aprobacion_desde_django_admin_y_bloqueo_de_reapertura(self):
        self.client.force_login(self.admin_user)
        url_admin = reverse("admin:permutas_solicitudpermuta_change", args=[self.permuta1.pk])
        with self.captureOnCommitCallbacks(execute=True):
            resp = self.client.post(
                url_admin,
                {
                    "solicitante": self.user_normal.pk,
                    "ciudad_origen": self.permuta1.ciudad_origen,
                    "ciudad_destino": self.permuta1.ciudad_destino,
                    "grado": self.permuta1.grado,
                    "estado": "aprobada",
                    "motivo_rechazo": "",
                    "documentos-TOTAL_FORMS": "1",
                    "documentos-INITIAL_FORMS": "1",
                    "documentos-MIN_NUM_FORMS": "0",
                    "documentos-MAX_NUM_FORMS": "1000",
                    "documentos-0-id": self.documento.pk,
                    "documentos-0-permuta": self.permuta1.pk,
                },
            )
        self.assertEqual(resp.status_code, 302)
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "aprobada")

        # Intentar devolverla a 'pendiente' desde Admin debe ser bloqueado
        self.client.post(
            url_admin,
            {
                "solicitante": self.user_normal.pk,
                "ciudad_origen": self.permuta1.ciudad_origen,
                "ciudad_destino": self.permuta1.ciudad_destino,
                "grado": self.permuta1.grado,
                "estado": "pendiente",
                "motivo_rechazo": "",
                "documentos-TOTAL_FORMS": "1",
                "documentos-INITIAL_FORMS": "1",
                "documentos-MIN_NUM_FORMS": "0",
                                "documentos-MAX_NUM_FORMS": "1000",
                "documentos-0-id": self.documento.pk,
                "documentos-0-permuta": self.permuta1.pk,
            },
        )
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "aprobada")

    def test_admin_impide_crear_solicitud_aprobada_sin_permiso_revisar(self):
        self.client.force_login(self.staff_sin_permiso)
        url_add = reverse("admin:permutas_solicitudpermuta_add")
        resp = self.client.post(
            url_add,
            {
                "solicitante": self.user_normal.pk,
                "ciudad_origen": "Temuco",
                "ciudad_destino": "Osorno",
                "grado": "Cabo Segundo",
                "estado": "aprobada",
                "motivo_rechazo": "",
                "documentos-TOTAL_FORMS": "0",
                "documentos-INITIAL_FORMS": "0",
                "documentos-MIN_NUM_FORMS": "0",
                "documentos-MAX_NUM_FORMS": "1000",
            },
        )
        self.assertEqual(resp.status_code, 403)
        self.assertFalse(SolicitudPermuta.objects.filter(ciudad_origen="Temuco").exists())


class PermutasConcurrenciaRealTests(TransactionTestCase):
    def test_aprobacion_concurrente_con_hilos_procesa_una_sola_vez(self):
        user = User.objects.create_user(
            username="concurrente_user",
            email="conc@test.cl",
            password="Password123!",
            first_name="Pedro",
            last_name="Soto",
        )
        permuta = SolicitudPermuta.objects.create(
            solicitante=user,
            ciudad_origen="Arica",
            ciudad_destino="Iquique",
            grado="Carabinero",
            estado="pendiente",
        )
        resultados = []
        barrera = threading.Barrier(2)

        def worker():
            try:
                barrera.wait(timeout=5)
                ok, _, _ = aprobar_solicitud_permuta(permuta.pk, notificar=False)
                resultados.append(ok)
            finally:
                connections.close_all()

        h1 = threading.Thread(target=worker)
        h2 = threading.Thread(target=worker)
        h1.start()
        h2.start()
        h1.join()
        h2.join()

        self.assertEqual(resultados.count(True), 1)
        self.assertEqual(resultados.count(False), 1)
        permuta.refresh_from_db()
        self.assertEqual(permuta.estado, "aprobada")


class DatosBancariosVisibilidadTests(TestCase):
    def test_oculta_datos_provisionales_sin_configuracion_oficial(self):
        ConfiguracionAportes.objects.all().delete()
        resp = self.client.get(reverse("core:haz_tu_aporte"))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, "[PROVISIONAL]")
        self.assertNotContains(resp, 'id="btn-copiar"')

    def test_oculta_datos_si_configuracion_tiene_campos_incompletos(self):
        ConfiguracionAportes.objects.create(
            banco="BancoEstado",
            titular="Fundación Sangre Verde",
            rut="",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="123456789",
            correo_contacto="aportes@fundacionsangreverde.cl",
        )
        resp = self.client.get(reverse("core:haz_tu_aporte"))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, 'id="btn-copiar"')

    def test_muestra_datos_y_boton_copiar_con_configuracion_vigente(self):
        ConfiguracionAportes.objects.create(
            banco="BancoEstado",
            titular="Fundación Sangre Verde",
            rut="65.123.456-7",
            tipo_cuenta="Cuenta Corriente",
            numero_cuenta="123456789",
            correo_contacto="aportes@fundacionsangreverde.cl",
        )
        resp = self.client.get(reverse("core:haz_tu_aporte"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "BancoEstado")
        self.assertContains(resp, 'id="btn-copiar"')

        


