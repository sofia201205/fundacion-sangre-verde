from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import (
    SolicitudPermuta,
    DocumentoPermuta,
    validar_archivo_ticar,
)


class PermutasRevisionIndependienteTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.admin = User.objects.create_superuser(
            username="admin_revision",
            email="admin@example.com",
            password="Prueba12345",
        )

        self.solicitante = User.objects.create_user(
            username="solicitante_revision",
            email="solicitante@example.com",
            password="Prueba12345",
        )

        self.permuta = SolicitudPermuta.objects.create(
            solicitante=self.solicitante,
            ciudad_origen="La Serena",
            ciudad_destino="Santiago",
            grado="Carabinero",
            estado="pendiente",
        )

        self.client.force_login(self.admin)

    def test_rechazo_desde_django_admin(self):
        respuesta = self.client.post(
            reverse(
                "admin:permutas_solicitudpermuta_change",
                args=[self.permuta.pk],
            ),
            {
                "solicitante": self.solicitante.pk,
                "ciudad_origen": "La Serena",
                "ciudad_destino": "Santiago",
                "grado": "Carabinero",
                "estado": "rechazada",
                "motivo_rechazo": "Documento vencido",
                "documentos-TOTAL_FORMS": "0",
                "documentos-INITIAL_FORMS": "0",
                "documentos-MIN_NUM_FORMS": "0",
                "documentos-MAX_NUM_FORMS": "1000",
            },
        )

        self.assertEqual(respuesta.status_code, 302)
        self.permuta.refresh_from_db()
        self.assertEqual(self.permuta.estado, "rechazada")

    def test_admin_rechaza_archivo_invalido(self):
        with TemporaryDirectory() as carpeta:
            campo = DocumentoPermuta._meta.get_field("archivo")

            with patch.object(
                campo,
                "storage",
                FileSystemStorage(location=carpeta),
            ):
                respuesta = self.client.post(
                    reverse("admin:permutas_documentopermuta_add"),
                    {
                        "permuta": self.permuta.pk,
                        "tipo": "TICAR",
                        "archivo": SimpleUploadedFile(
                            "prueba.txt",
                            b"Contenido ficticio",
                            content_type="text/plain",
                        ),
                    },
                )

                self.assertEqual(
                    DocumentoPermuta.objects.count(), 0
                )
                self.assertEqual(respuesta.status_code, 200)

    def test_extension_debe_coincidir_con_contenido(self):
        archivo = SimpleUploadedFile(
            "credencial.png",
            b"%PDF-1.4 contenido ficticio",
            content_type="image/png",
        )

        with self.assertRaises(ValidationError):
            validar_archivo_ticar(archivo)
