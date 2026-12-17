from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch
from django.core.files.storage import FileSystemStorage
from django.test import SimpleTestCase
from .models import DocumentoSolicitud
from django.utils.datastructures import MultiValueDict

from .forms import NuevaSolicitudForm


class DocumentosDePrueba:
    def setUp(self):
        super().setUp()
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        campo = DocumentoSolicitud._meta.get_field("archivo")
        self.enterContext(patch.object(campo, "storage", FileSystemStorage(carpeta.name)))

    def documentos(self):
        return {
            campo: SimpleUploadedFile(campo + ".pdf", b"%PDF-1.4 " + campo.encode())
            for campo in ("ticar", "cedula")
        }


class DocumentosSolicitudTests(DocumentosDePrueba, SimpleTestCase):
    def revisar(self, *omitidos, extras=0, invalido=None):
        files = MultiValueDict()
        for campo, archivo in self.documentos().items():
            if campo not in omitidos:
                files[campo] = archivo
        if invalido:
            files[invalido] = SimpleUploadedFile("falso.pdf", b"texto")
        files.setlist("archivos", [
            SimpleUploadedFile(f"extra{i}.pdf", b"%PDF-1.4") for i in range(extras)
        ])
        form = NuevaSolicitudForm(data={}, files=files)
        # Aislar la sección de documentos del resto de los campos.
        for nombre in list(form.fields):
            if nombre not in ("ticar", "cedula", "archivos"):
                del form.fields[nombre]
        form.full_clean()
        return form

    def test_faltan_ambos(self):
        self.assertEqual(set(self.revisar("ticar", "cedula").errors), {"ticar", "cedula"})

    def test_falta_ticar(self):
        self.assertIn("ticar", self.revisar("ticar", extras=1).errors)

    def test_falta_cedula(self):
        self.assertIn("cedula", self.revisar("cedula", extras=1).errors)

    def test_ambos_obligatorios_sin_extras(self):
        form = self.revisar()
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual([a.name for a in form.cleaned_data["archivos"]], ["ticar.pdf", "cedula.pdf"])

    def test_limite_total(self):
        self.assertEqual(len(self.revisar(extras=3).cleaned_data["archivos"]), 5)
        self.assertIn("archivos", self.revisar(extras=4).errors)

    def test_rechaza_pdf_invalido(self):
        for campo in ("ticar", "cedula"):
            self.assertIn(campo, self.revisar(invalido=campo).errors)
