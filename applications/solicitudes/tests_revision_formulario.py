from django.test import TestCase

from applications.solicitudes.forms import RevisionSolicitudForm


class RevisionSolicitudFormTextoTests(TestCase):
    def test_opcion_vacia_en_espanol(self):
        form = RevisionSolicitudForm()
        opciones = list(form.fields["resultado"].choices)
        self.assertEqual(opciones[0], ("", "Seleccione una opción"))
        html = str(form["resultado"])
        self.assertIn("Seleccione una opción", html)
        self.assertNotIn("Select an option", html)

    def test_conserva_resultados_validos(self):
        form = RevisionSolicitudForm()
        valores = [valor for valor, _ in form.fields["resultado"].choices]
        self.assertEqual(valores.count(""), 1)
        self.assertIn("aprobada", valores)
        self.assertIn("rechazada", valores)

    def test_resultado_vacio_es_obligatorio(self):
        form = RevisionSolicitudForm(data={"resultado": "", "observaciones": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("resultado", form.errors)
