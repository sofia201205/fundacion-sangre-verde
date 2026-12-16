import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from applications.usuarios.forms import validar_documento_registro
from applications.usuarios.models import Rol, Usuario

PDF_FICTICIO = b"%PDF-1.4 documento ficticio de prueba"
PNG_FICTICIO = b"\x89PNG\r\n\x1a\n" + b"0" * 20


class DocumentosRegistroTests(TestCase):
    def setUp(self):
        self.directorio = tempfile.mkdtemp()
        almacenamiento = FileSystemStorage(location=self.directorio)
        self.campos = [
            Usuario._meta.get_field("documento_ticar"),
            Usuario._meta.get_field("documento_cedula"),
        ]
        self.originales = [campo.storage for campo in self.campos]
        for campo in self.campos:
            campo.storage = almacenamiento

    def tearDown(self):
        for campo, original in zip(self.campos, self.originales):
            campo.storage = original
        shutil.rmtree(self.directorio, ignore_errors=True)

    def datos_registro(self):
        return {
            "nombres": "Persona",
            "apellidos": "Ficticia",
            "rut": "12.345.678-5",
            "ciudad_residencia": "Coquimbo",
            "correo": "registro.ficticio@example.com",
            "telefono": "912345678",
            "contrasena_hash": "Registro-Ficticio-2026!",
            "tipo_solicitante": "Familiar",
        }

    def crear_usuario_con_documentos(self):
        usuario = Usuario.objects.create(
            rol=Rol.objects.get(nombre_rol="Solicitante"),
            nombres="Persona",
            apellidos="Pendiente",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo="pendiente.ficticio@example.com",
            telefono="912345678",
            contrasena_hash="sin-uso",
            tipo_solicitante="Familiar",
            estado_cuenta=False,
        )
        usuario.documento_ticar.save("ticar.pdf", ContentFile(PDF_FICTICIO))
        usuario.documento_cedula.save("cedula.png", ContentFile(PNG_FICTICIO))
        return usuario

    def test_registro_sin_documentos_es_rechazado(self):
        respuesta = self.client.post(
            reverse("usuarios:registrar_cuenta"), self.datos_registro()
        )

        self.assertEqual(respuesta.status_code, 200)
        errores = respuesta.context["form"].errors
        self.assertIn("documento_ticar", errores)
        self.assertIn("documento_cedula", errores)
        self.assertFalse(
            Usuario.objects.filter(correo="registro.ficticio@example.com").exists()
        )

    def test_registro_con_documentos_guarda_ambos_archivos(self):
        datos = self.datos_registro()
        datos["documento_ticar"] = SimpleUploadedFile(
            "ticar.pdf", PDF_FICTICIO, content_type="application/pdf"
        )
        datos["documento_cedula"] = SimpleUploadedFile(
            "cedula.png", PNG_FICTICIO, content_type="image/png"
        )

        respuesta = self.client.post(reverse("usuarios:registrar_cuenta"), datos)

        self.assertTemplateUsed(respuesta, "usuarios/registro_exitoso.html")
        usuario = Usuario.objects.get(correo="registro.ficticio@example.com")
        self.assertFalse(usuario.estado_cuenta)
        self.assertTrue(usuario.documento_ticar.name.startswith("registro/"))
        self.assertTrue(usuario.documento_cedula.name.startswith("registro/"))

    def test_rechaza_formato_contenido_y_tamano_invalidos(self):
        casos = [
            SimpleUploadedFile("programa.exe", PDF_FICTICIO),
            SimpleUploadedFile("falso.pdf", PNG_FICTICIO),
            SimpleUploadedFile("grande.pdf", b"%PDF" + b"0" * (5 * 1024 * 1024)),
        ]
        for archivo in casos:
            with self.subTest(archivo=archivo.name):
                with self.assertRaises(ValidationError):
                    validar_documento_registro(archivo)

    def test_sin_sesion_no_puede_descargar(self):
        usuario = self.crear_usuario_con_documentos()
        url = reverse(
            "usuarios:descargar_documento_registro", args=[usuario.pk, "ticar"]
        )

        respuesta = self.client.get(url)

        self.assertEqual(respuesta.status_code, 302)

    def test_usuario_no_administrador_no_puede_descargar(self):
        usuario = self.crear_usuario_con_documentos()
        otra_cuenta = get_user_model().objects.create_user(
            username="otra.persona@example.com",
            email="otra.persona@example.com",
            password="Otra-Persona-2026!",
        )
        self.client.force_login(otra_cuenta)

        respuesta = self.client.get(
            reverse(
                "usuarios:descargar_documento_registro", args=[usuario.pk, "cedula"]
            )
        )

        self.assertEqual(respuesta.status_code, 403)

    def test_administrador_descarga_documentos(self):
        usuario = self.crear_usuario_con_documentos()
        administrador = get_user_model().objects.create_superuser(
            username="admin.ficticio@example.com",
            email="admin.ficticio@example.com",
            password="Admin-Ficticio-2026!",
        )
        self.client.force_login(administrador)

        respuesta = self.client.get(
            reverse(
                "usuarios:descargar_documento_registro", args=[usuario.pk, "ticar"]
            )
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(b"".join(respuesta.streaming_content), PDF_FICTICIO)
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")

        respuesta_invalida = self.client.get(
            reverse(
                "usuarios:descargar_documento_registro", args=[usuario.pk, "otro"]
            )
        )
        self.assertEqual(respuesta_invalida.status_code, 404)