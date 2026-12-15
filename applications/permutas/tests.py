from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from applications.permutas.models import SolicitudPermuta, DocumentoPermuta, CoincidenciaPermuta
from applications.donaciones.models import ConfiguracionAportes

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
        # Usuario staff SIN el permiso específico (debe ser bloqueado con 403)
        self.staff_sin_permiso = User.objects.create_user(
            username="staff_raso",
            email="staff@test.cl",
            password="Password123!",
            is_staff=True,
            is_superuser=False,
        )
        # Usuario CON el permiso específico pero NO superusuario (debe pasar con 200)
        self.admin_user = User.objects.create_user(
            username="revisor_permutas",
            email="revisor@test.cl",
            password="Password123!",
            is_staff=True,
            is_superuser=False,
        )

        permiso_revisar = Permission.objects.get(
            codename="revisar_permuta",
            content_type__app_label="permutas",
        )
        self.admin_user.user_permissions.add(permiso_revisar)

        self.permuta1 = SolicitudPermuta.objects.create(
            solicitante=self.user_normal,
            ciudad_origen="La Serena",
            ciudad_destino="Santiago",
            grado="Carabinero",
            estado="pendiente",
        )
        archivo_prueba = SimpleUploadedFile("ticar.pdf", b"%PDF-1.4 contenido prueba", content_type="application/pdf")
        self.documento = DocumentoPermuta.objects.create(
            permuta=self.permuta1,
            archivo=archivo_prueba,
        )

    def tearDown(self):
        if self.documento.archivo:
            self.documento.archivo.delete(save=False)

    def test_permisos_revisar_permutas_y_descargar_credencial(self):
        # 1. Usuario normal debe recibir 403
        self.client.force_login(self.user_normal)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 403)
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 403)

        # 2. Usuario is_staff SIN permiso específico debe recibir 403 en vista, POST y descarga
        self.client.force_login(self.staff_sin_permiso)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 403)
        self.assertEqual(self.client.post(reverse("revisar_permutas_admin"), {
            "permuta_id": self.permuta1.id,
            "accion": "aprobar",
        }).status_code, 403)
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 403)

        # 3. Usuario autorizado NO superusuario debe acceder con 200
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse("revisar_permutas_admin")).status_code, 200)
        self.assertEqual(self.client.get(reverse("descargar_credencial", args=[self.documento.pk])).status_code, 200)

        # 4. Validar que el archivo está en almacenamiento privado y no accesible por /media/
        self.assertIn("credenciales_privadas", self.documento.archivo.path)
        resp_url_publica = self.client.get(f"/media/{self.documento.archivo.name}")
        self.assertEqual(resp_url_publica.status_code, 404)

    def test_rechazo_exige_motivo_en_vista_y_modelo(self):
        self.client.force_login(self.admin_user)
        # Intentar rechazar sin motivo en vista no debe cambiar el estado
        self.client.post(reverse("revisar_permutas_admin"), {
            "permuta_id": self.permuta1.id,
            "accion": "rechazar",
            "motivo": "   ",
        })
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "pendiente")

        # Intentar guardar rechazada sin motivo en modelo/admin debe lanzar ValidationError
        self.permuta1.estado = "rechazada"
        self.permuta1.motivo_rechazo = ""
        with self.assertRaises(ValidationError):
            self.permuta1.full_clean()

    def test_evitar_aprobacion_y_correos_duplicados(self):
        from django.test import RequestFactory
        from django.contrib.messages.storage.fallback import FallbackStorage
        from applications.permutas.views import revisar_permutas_admin

        factory = RequestFactory()
        mail.outbox.clear()

        def enviar_post():
            req = factory.post(reverse("revisar_permutas_admin"), {
                "permuta_id": self.permuta1.id,
                "accion": "aprobar",
            })
            req.user = self.admin_user
            setattr(req, "session", "session")
            setattr(req, "_messages", FallbackStorage(req))
            return revisar_permutas_admin(req)

        # Primera aprobación: cambia a aprobada y envía 1 correo
        with self.captureOnCommitCallbacks(execute=True):
            enviar_post()
        self.permuta1.refresh_from_db()
        self.assertEqual(self.permuta1.estado, "aprobada")
        self.assertEqual(len(mail.outbox), 1)

        # Segunda aprobación repetida: no vuelve a enviar correos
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

        # Si permuta2 deja de estar aprobada, no debe mostrarse como compatible
        permuta2.estado = "rechazada"
        permuta2.motivo_rechazo = "Documentación vencida"
        permuta2.save()

        self.client.force_login(self.user_normal)
        resp = self.client.get(reverse("lista_permutas"))
        self.assertEqual(len(resp.context["permutas_compatibles"]), 0)

        def test_no_reporta_envio_exitoso_si_falla_correo_al_aprobar(self):
                from unittest.mock import patch
                from django.contrib.messages import get_messages
        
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
        
        def test_aprobacion_desde_django_admin_funciona_atomicamente(self):
                self.client.force_login(self.admin_user)
                url_admin = reverse("admin:permutas_solicitudpermuta_change", args=[self.permuta1.pk])
                resp = self.client.post(url_admin, {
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
                })
                self.assertEqual(resp.status_code, 302)
                self.permuta1.refresh_from_db()
                self.assertEqual(self.permuta1.estado, "aprobada")

class DatosBancariosVisibilidadTests(TestCase):
    def test_oculta_datos_provisionales_sin_configuracion_oficial(self):
        ConfiguracionAportes.objects.all().delete()
        resp = self.client.get(reverse("core:haz_tu_aporte"))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, "[PROVISIONAL]")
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


